// Two Above's colours for its store pictures, on the Cowdrey family template (design/app-store/store-frame.mjs, a
// word-for-word copy of the master, whose own THEMES.twodegrees is the earlier sky blue): the app icon's late sunset
// (SKY in scripts/make-icon.py), dark blue at the top through a dusty rose to orange, and a lighter one on the
// MacBook's desktop. The template puts its three ground colours at 0, 45 and 100%, so the stops in between are
// written into the second and third.
export const THEME = {
  ground: ['#12306F', '#2F5FA8 36%, #6365A0', '#B9707F 60%, #FF7F36 80%, #FFA23F'],
  glow: 'rgba(90, 140, 214, .20)', floor: 'rgba(255, 190, 110, .28)',
  ink: '#FFFFFF', sub: '#FFE9D6', base: '#12306F',
  desk: ['#4A78BE', '#E3917F', '#FFB45E'],
};

// One idea a picture, in the same order on every device: a one-line Fraunces headline and one sub-line.
export const STORIES = [
  { head: 'Never convert again.', sub: '°F and °C, side by side on every reading.' },
  { head: 'Plan your week.', sub: 'Highs, lows and the chance of rain.' },
  { head: 'More than a number.', sub: 'Air quality, visibility, the moon and more.' },
  { head: 'Home and far away.', sub: 'Up to 20 places, each with its local time.' },
  { head: 'Weather at a glance.', sub: 'Widgets in three sizes, for any city.' },
];
export const MAC_STORIES = [
  STORIES[0], STORIES[1], STORIES[2],
  { head: 'Weather at a glance.', sub: STORIES[4].sub },
  { head: 'Up in your menu bar.', sub: 'And in your Dock, where the icon shows the weather.' },
];
