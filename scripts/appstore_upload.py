"""Fills in the App Store version page through the App Store Connect API: text (from
appstore/metadata.json), screenshots (from appstore/screenshots), copyright, review notes, and the build.

Env: ASC_KEY_ID, ASC_ISSUER_ID, ASC_KEY_P8 (the API key), BUILD (a build number, or empty for the newest
processed one), CONTACT_NAME / CONTACT_PHONE / CONTACT_EMAIL (App Review's contact; empty leaves it as is),
SUBMIT=1 to submit the version for App Review once it's filled in, SKIP_SCREENSHOTS=1 to keep the
screenshots already uploaded, REPLACE_WAITING=1 to take a version out of review first (a submission that's
waiting for review is cancelled, so its version can be edited and given a newer build). Run by .github/workflows/appstore-metadata.yml. Needs PyJWT and cryptography.
PLATFORM is IOS (the default) or MAC_OS. The Mac shares the iPhone app's App Store record; its version page
has its own text (the "mac" entries in metadata.json, over the shared ones) and screenshots ("screenshotsMac").
App-level settings (categories, subtitle, content rights) are shared by both, so on the Mac they are only
changed when App Store Connect lets them be, and a version waiting for review, in review or on sale is
never changed.
Screenshots replace whatever is in each set, so running it twice is safe.
"""
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.request

import jwt

API = "https://api.appstoreconnect.apple.com/v1"
BUNDLE_ID = "com.bradcowdrey.twodegrees"
EDITABLE = "PREPARE_FOR_SUBMISSION,DEVELOPER_REJECTED,REJECTED,METADATA_REJECTED,INVALID_BINARY"
ROOT = os.path.join(os.path.dirname(__file__), "..", "appstore")
PLATFORM = (os.environ.get("PLATFORM") or "IOS").strip().upper()
if PLATFORM not in ("IOS", "MAC_OS"):
    raise SystemExit(f"::error::PLATFORM must be IOS or MAC_OS, not {PLATFORM}")
# App-level details can only be changed while the app info is being prepared (not while a version waits for review).
INFO_EDITABLE = ("PREPARE_FOR_SUBMISSION", "DEVELOPER_REJECTED", "REJECTED", "METADATA_REJECTED")


def token():
    now = int(time.time())
    return jwt.encode({"iss": os.environ["ASC_ISSUER_ID"], "iat": now, "exp": now + 1100, "aud": "appstoreconnect-v1"},
                      os.environ["ASC_KEY_P8"], algorithm="ES256", headers={"kid": os.environ["ASC_KEY_ID"], "typ": "JWT"})


def call(method, path, body=None, soft=False):
    """Calls the API. A failure stops the run, or with soft=True is reported as a warning and returns None."""
    url = path if path.startswith("http") else API + path
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={"Authorization": "Bearer " + token(), "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req) as r:
            text = r.read()
            return json.loads(text) if text else {}
    except urllib.error.HTTPError as e:
        detail = e.read().decode()
        try:   # Apple's reasons, every associated one, on one line so they show in the annotation
            parts = []
            for x in json.loads(detail).get("errors", []):
                parts.append(f"{x.get('title', '')}: {x.get('detail', '')}")
                for group in ((x.get("meta") or {}).get("associatedErrors") or {}).values():
                    parts += [f"[{a.get('code', '')}] {a.get('detail', a.get('title', ''))}" for a in group if isinstance(a, dict)]
            detail = " | ".join(parts) or detail
        except ValueError:
            pass
        print(f"::{'warning' if soft else 'error'}::{method} {path} → {e.code}: {' '.join(detail.split())[:1500]}")
        if soft:
            return None
        raise SystemExit(1)


def step(text):
    print(f"== {text}", flush=True)


def take_out_of_review(app):
    """Cancels this platform's review submission that's waiting for review, and waits until its version can be edited."""
    waiting = call("GET", f"/reviewSubmissions?filter[app]={app['id']}&filter[platform]={PLATFORM}&filter[state]=WAITING_FOR_REVIEW")["data"]
    if not waiting:
        print("nothing waiting for review")
        return
    for sub in waiting:
        call("PATCH", f"/reviewSubmissions/{sub['id']}", {"data": {"type": "reviewSubmissions", "id": sub["id"], "attributes": {"canceled": True}}})
        print(f"cancelled the submission from {sub['attributes'].get('submittedDate') or 'earlier'}")
    for _ in range(45):   # Apple takes a moment to hand the version back
        if call("GET", f"/apps/{app['id']}/appStoreVersions?filter[platform]={PLATFORM}&filter[appStoreState]={EDITABLE}")["data"]:
            print("the version can be edited again")
            return
        time.sleep(20)
    print("::error::The version is still not editable 15 minutes after cancelling. Check App Store Connect.")
    raise SystemExit(1)


def main():
    meta = json.load(open(os.path.join(ROOT, "metadata.json")))
    mac = PLATFORM == "MAC_OS"
    if mac:
        # The Mac's own description, review notes and so on, over the shared ones.
        # The iPhone's What's New is left out, so only a Mac one is ever used.
        shared = {k: v for k, v in meta.items() if k != "whatsNew"}
        meta = {**shared, **meta.get("mac", {}), "screenshots": meta.get("screenshotsMac", {})}

    step(f"App and version ({PLATFORM})")
    app = call("GET", f"/apps?filter[bundleId]={BUNDLE_ID}")["data"][0]
    if os.environ.get("REPLACE_WAITING") == "1":
        # Only take a version out of review once the build that replaces it is ready, so it is never left
        # out of review with nothing to submit.
        number = os.environ.get("BUILD", "").strip()
        ready = call("GET", f"/builds?filter[app]={app['id']}&filter[preReleaseVersion.platform]={PLATFORM}&filter[processingState]=VALID"
                            + (f"&filter[version]={number}" if number else "") + "&limit=1")["data"]
        if not ready:
            print(f"::error::Build {number or '(newest)'} isn't processed yet, so the waiting version was left in review. Try again in a few minutes.")
            raise SystemExit(1)
        step("Taking the waiting version out of review")
        take_out_of_review(app)
    versions = call("GET", f"/apps/{app['id']}/appStoreVersions?filter[platform]={PLATFORM}&filter[appStoreState]={EDITABLE}")["data"]
    if not versions and mac:
        # Apple allows one Mac version in flight; one waiting for review or in review is left alone.
        busy = call("GET", f"/apps/{app['id']}/appStoreVersions?filter[platform]=MAC_OS&filter[appStoreState]="
                           "WAITING_FOR_REVIEW,IN_REVIEW,PENDING_DEVELOPER_RELEASE,PENDING_APPLE_RELEASE,PROCESSING_FOR_APP_STORE")["data"]
        if busy:
            a = busy[0]["attributes"]
            print(f"::error::Mac version {a['versionString']} is {a['appStoreState']}, so there's nothing to fill in. Run with replace_waiting to take it out of review first.")
            raise SystemExit(1)
    if not versions:
        # An update to the live app (or the Mac's first version): start the next version, numbered from
        # VERSION (the build check below renames it if the build says otherwise). The live version is not touched.
        wanted = open(os.path.join(ROOT, "..", "VERSION")).read().strip()
        created = call("POST", "/appStoreVersions", {"data": {"type": "appStoreVersions",
                       "attributes": {"platform": PLATFORM, "versionString": wanted, "releaseType": "AFTER_APPROVAL"},
                       "relationships": {"app": {"data": {"type": "apps", "id": app["id"]}}}}})
        print(f"started version {wanted}, released as soon as Apple approves it")
        versions = [created["data"]]
    version = versions[0]
    # Anything already on the App Store for this platform means this is an update, which needs What's New
    # text. The Mac's first version has none, and Apple refuses What's New on a first version.
    is_update = bool(call("GET", f"/apps/{app['id']}/appStoreVersions?filter[platform]={PLATFORM}&filter[appStoreState]=READY_FOR_SALE&limit=1")["data"])
    print(f"app {app['attributes']['name']}, version {version['attributes']['versionString']} ({version['attributes']['appStoreState']})")

    step("Categories")
    infos = call("GET", f"/apps/{app['id']}/appInfos")["data"]
    if mac:
        # Shared with the iPhone app. Only change them while they are being prepared, never while the
        # iPhone version that carries them waits for review or is in review.
        info = next((i for i in infos if (i["attributes"].get("state") or i["attributes"].get("appStoreState")) in INFO_EDITABLE), None)
    else:
        info = next(i for i in infos if i["attributes"].get("appStoreState") not in ("READY_FOR_SALE", "REPLACED_WITH_NEW_INFO"))
    if info:
        done = call("PATCH", f"/appInfos/{info['id']}", {"data": {"type": "appInfos", "id": info["id"], "relationships": {
                    "primaryCategory": {"data": {"type": "appCategories", "id": meta["primaryCategory"]}},
                    "secondaryCategory": {"data": {"type": "appCategories", "id": meta["secondaryCategory"]}}}}}, soft=mac)
        print(f"{meta['primaryCategory']}, {meta['secondaryCategory']}" if done is not None else "kept as they are")
    else:
        print("shared with the iPhone app and not editable right now; kept as they are")

    step("Name and subtitle")
    # The app's name, and the line under it on the App Store, which search weighs heavily. Only the version being
    # prepared can change it.
    if meta.get("subtitle") and info:
        info_locs = call("GET", f"/appInfos/{info['id']}/appInfoLocalizations")["data"]
        info_loc = next((l for l in info_locs if l["attributes"]["locale"] == meta["locale"]), None)
        if info_loc:
            if call("PATCH", f"/appInfoLocalizations/{info_loc['id']}", {"data": {"type": "appInfoLocalizations", "id": info_loc["id"],
                    "attributes": {"subtitle": meta["subtitle"], **({"name": meta["name"]} if meta.get("name") else {})}}}, soft=mac) is not None:
                print(f"{meta['name']}: {meta['subtitle']}" if meta.get("name") else meta["subtitle"])
    elif not info:
        print("kept as it is")

    step("Content rights")
    if call("PATCH", f"/apps/{app['id']}", {"data": {"type": "apps", "id": app["id"],
            "attributes": {"contentRightsDeclaration": "USES_THIRD_PARTY_CONTENT"}}}, soft=mac) is not None:
        print("uses third-party content (weather data, alerts, radar and map tiles under their free licences, credited in the app)")

    step("Copyright")
    call("PATCH", f"/appStoreVersions/{version['id']}",
         {"data": {"type": "appStoreVersions", "id": version["id"], "attributes": {"copyright": meta["copyright"]}}})

    step("Text")
    locs = call("GET", f"/appStoreVersions/{version['id']}/appStoreVersionLocalizations")["data"]
    loc = next((l for l in locs if l["attributes"]["locale"] == meta["locale"]), locs[0])
    call("PATCH", f"/appStoreVersionLocalizations/{loc['id']}", {"data": {
        "type": "appStoreVersionLocalizations", "id": loc["id"],
        "attributes": {**{k: meta[k] for k in ("description", "keywords", "promotionalText", "supportUrl", "marketingUrl")},
                       **({"whatsNew": meta["whatsNew"]} if is_update and meta.get("whatsNew") else {})}}})
    print(f"{loc['attributes']['locale']}: description, keywords, promotional text, support and marketing URLs" + (", what's new" if is_update else ""))

    step("Build")
    number = os.environ.get("BUILD", "").strip()
    query = f"/builds?filter[app]={app['id']}&filter[preReleaseVersion.platform]={PLATFORM}&filter[processingState]=VALID&sort=-uploadedDate&limit=20"
    if number:
        query += f"&filter[version]={number}"
    builds = call("GET", query)["data"]
    if not builds:
        print(f"::error::No processed build {number or ''} yet; Apple may still be processing it. Try again in a few minutes.")
        raise SystemExit(1)
    build = builds[0]
    # The version's number must match the build's (CFBundleShortVersionString): a 1.0 version can't take a 2.1.0 build.
    pre = call("GET", f"/builds/{build['id']}/preReleaseVersion")["data"]["attributes"]["version"]
    if version["attributes"]["versionString"] != pre:
        call("PATCH", f"/appStoreVersions/{version['id']}", {"data": {"type": "appStoreVersions", "id": version["id"], "attributes": {"versionString": pre}}})
        print(f"version {version['attributes']['versionString']} renamed {pre} to match the build")
        version["attributes"]["versionString"] = pre
    call("PATCH", f"/appStoreVersions/{version['id']}/relationships/build", {"data": {"type": "builds", "id": build["id"]}})
    print(f"build {build['attributes']['version']}")

    step("App Review notes and contact")
    detail = call("GET", f"/appStoreVersions/{version['id']}/appStoreReviewDetail").get("data")
    attrs = {"notes": meta["reviewNotes"], "demoAccountRequired": False}
    name = os.environ.get("CONTACT_NAME", "").strip().split(" ", 1)
    for key, value in [("contactFirstName", name[0] if name[0] else ""), ("contactLastName", name[1] if len(name) > 1 else ""),
                       ("contactPhone", os.environ.get("CONTACT_PHONE", "").strip()), ("contactEmail", os.environ.get("CONTACT_EMAIL", "").strip())]:
        if value:
            print(f"::add-mask::{value}")   # the repository and its logs are public
            attrs[key] = value
    if not (attrs.get("contactPhone") and attrs.get("contactEmail")):
        # Without them, reuse the contact App Review already has from an earlier version, of any platform
        # (the Mac's first version takes the iPhone app's).
        for other in call("GET", f"/apps/{app['id']}/appStoreVersions?limit=20")["data"]:
            if other["id"] == version["id"]:
                continue
            got = (call("GET", f"/appStoreVersions/{other['id']}/appStoreReviewDetail").get("data") or {}).get("attributes") or {}
            if got.get("contactPhone") and got.get("contactEmail"):
                for key in ("contactFirstName", "contactLastName", "contactPhone", "contactEmail"):
                    if got.get(key) and not attrs.get(key):
                        print(f"::add-mask::{got[key]}")
                        attrs[key] = got[key]
                print(f"contact reused from version {other['attributes']['versionString']}")
                break
    if "contactPhone" in attrs:
        print("contact details set")
    if detail:
        call("PATCH", f"/appStoreReviewDetails/{detail['id']}", {"data": {"type": "appStoreReviewDetails", "id": detail["id"], "attributes": attrs}})
    else:
        call("POST", "/appStoreReviewDetails", {"data": {"type": "appStoreReviewDetails", "attributes": attrs,
             "relationships": {"appStoreVersion": {"data": {"type": "appStoreVersions", "id": version["id"]}}}}})
    print("notes set; sign-in not required (your contact details stay yours to enter)")

    if os.environ.get("SKIP_SCREENSHOTS") == "1":
        print("== Screenshots: kept as uploaded")
    else:
        step("Screenshots")
        sets = call("GET", f"/appStoreVersionLocalizations/{loc['id']}/appScreenshotSets")["data"]
        for display, files in meta["screenshots"].items():
            shot_set = next((s for s in sets if s["attributes"]["screenshotDisplayType"] == display), None)
            if not shot_set:
                shot_set = call("POST", "/appScreenshotSets", {"data": {"type": "appScreenshotSets",
                                "attributes": {"screenshotDisplayType": display},
                                "relationships": {"appStoreVersionLocalization": {"data": {"type": "appStoreVersionLocalizations", "id": loc["id"]}}}}})["data"]
            for old in call("GET", f"/appScreenshotSets/{shot_set['id']}/appScreenshots")["data"]:
                call("DELETE", f"/appScreenshots/{old['id']}")
            for name in files:
                data = open(os.path.join(ROOT, "screenshots", name), "rb").read()
                shot = call("POST", "/appScreenshots", {"data": {"type": "appScreenshots",
                            "attributes": {"fileName": name, "fileSize": len(data)},
                            "relationships": {"appScreenshotSet": {"data": {"type": "appScreenshotSets", "id": shot_set["id"]}}}}})["data"]
                for op in shot["attributes"]["uploadOperations"]:
                    part = data[op["offset"]:op["offset"] + op["length"]]
                    req = urllib.request.Request(op["url"], data=part, method=op["method"],
                                                 headers={h["name"]: h["value"] for h in op["requestHeaders"]})
                    urllib.request.urlopen(req).read()
                call("PATCH", f"/appScreenshots/{shot['id']}", {"data": {"type": "appScreenshots", "id": shot["id"],
                     "attributes": {"uploaded": True, "sourceFileChecksum": hashlib.md5(data).hexdigest()}}})
                print(f"{display}: {name}")

        # Apple processes uploads for a moment; report any it rejects.
        time.sleep(20)
        problems = []
        for s in call("GET", f"/appStoreVersionLocalizations/{loc['id']}/appScreenshotSets")["data"]:
            for shot in call("GET", f"/appScreenshotSets/{s['id']}/appScreenshots")["data"]:
                state = (shot["attributes"].get("assetDeliveryState") or {}).get("state")
                if state == "FAILED":
                    problems.append(f"{shot['attributes']['fileName']}: {shot['attributes']['assetDeliveryState'].get('errors')}")
        for p in problems:
            print(f"::error::Screenshot rejected: {p}")
        if problems:
            raise SystemExit(1)
    if os.environ.get("SUBMIT") == "1":
        step("Waiting for Apple to finish processing the screenshots")
        for _ in range(60):
            states = [((shot["attributes"].get("assetDeliveryState") or {}).get("state"))
                      for st in call("GET", f"/appStoreVersionLocalizations/{loc['id']}/appScreenshotSets")["data"]
                      for shot in call("GET", f"/appScreenshotSets/{st['id']}/appScreenshots")["data"]]
            if all(x == "COMPLETE" for x in states):
                break
            print(f"{states.count('COMPLETE')} of {len(states)} ready")
            time.sleep(20)
        step("Submit for App Review")
        open_subs = call("GET", f"/reviewSubmissions?filter[app]={app['id']}&filter[platform]={PLATFORM}&filter[state]=READY_FOR_REVIEW")["data"]
        sub = open_subs[0] if open_subs else call("POST", "/reviewSubmissions", {"data": {"type": "reviewSubmissions",
              "attributes": {"platform": PLATFORM}, "relationships": {"app": {"data": {"type": "apps", "id": app["id"]}}}}})["data"]
        if not call("GET", f"/reviewSubmissions/{sub['id']}/items")["data"]:
            call("POST", "/reviewSubmissionItems", {"data": {"type": "reviewSubmissionItems", "relationships": {
                 "reviewSubmission": {"data": {"type": "reviewSubmissions", "id": sub["id"]}},
                 "appStoreVersion": {"data": {"type": "appStoreVersions", "id": version["id"]}}}}})
        call("PATCH", f"/reviewSubmissions/{sub['id']}", {"data": {"type": "reviewSubmissions", "id": sub["id"], "attributes": {"submitted": True}}})
        state = call("GET", f"/reviewSubmissions/{sub['id']}")["data"]["attributes"]["state"]
        print(f"::notice::Submitted version {version['attributes']['versionString']} (build {build['attributes']['version']}) for App Review: {state}.")
        return
    print(f"::notice::Version {version['attributes']['versionString']} is filled in with build {build['attributes']['version']}: text, screenshots, copyright and review notes. Add your contact details under App Review Information, then Add for Review.")


if __name__ == "__main__":
    main()
