// Two Above's colours for its store pictures, on the Cowdrey family template (design/app-store/store-frame.mjs, a
// word-for-word copy of the master, whose own THEMES.twodegrees is the earlier sky blue): the app icon's sunset,
// from ember through wine to plum, and a brighter sunset on the MacBook's desktop.
export const THEME = {
  ground: ['#B9452F', '#7F2550', '#2B0F35'], glow: 'rgba(255, 170, 84, .34)', floor: 'rgba(232, 67, 107, .26)',
  ink: '#FFFAF4', sub: '#FFE0C8', base: '#2B0F35',
  desk: ['#C93A62', '#FF7A45', '#FFC46B'],
};

// One idea a picture, in the same order on every device: a one-line Fraunces headline and one sub-line.
export const STORIES = [
  { head: 'Never convert again.', sub: '°F and °C, side by side on every reading.' },
  { head: 'Plan your week.', sub: 'Highs, lows and the chance of rain.' },
  { head: 'More than a number.', sub: 'Air quality, visibility, the moon and more.' },
  { head: 'Home and far away.', sub: 'Up to 20 places, each with its local time.' },
  { head: 'Look, don’t tap.', sub: 'Widgets in three sizes, for any city.' },
];
export const MAC_STORIES = [
  STORIES[0], STORIES[1], STORIES[2],
  { head: 'Look, don’t click.', sub: STORIES[4].sub },
  { head: 'Up in your menu bar.', sub: 'And in your Dock, where the icon shows the weather.' },
];
