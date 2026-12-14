/* ==========================================================================
   Custom Classic Cars: site configuration
   Edit this file to change wording, builds, photos, 3D car colours, the
   enquiry form and assets. No build step needed: save it and reload.

   Build descriptions only state what is visible in the photos. Add engine,
   drivetrain, auction lot numbers or results here once confirmed.
   ========================================================================== */
// Exploded view of the split-window: each part group moves by its offset (metres: x out,
// y up, z back; mx mirrors x per side). Labels follow the build book; no costs or invoices.
const SPLIT63_EXPLODE = [
  { m: '^(Body|Greenhouse|Glass|WindowTrim|APillar|VentDiv|bvent|Trim|Plate|VentInserts|Underbody)', off: [0, 1.65, 0], label: 'Body', note: 'Fibreglass shell, metallic charcoal gray, polished trim' },
  { m: '^X_Hood', off: [0, 2.3, -0.3], label: 'Hood', note: 'With the two hood inserts' },
  { m: '^Interior', off: [0, 0.78, 0.15], label: 'Interior', note: 'Custom upholstery, Dakota Digital gauges' },
  { m: '^X_Engine', off: [0, 0.62, -0.15], label: 'LS3 6.2 L V8', note: '500 hp, fabricated intake, polished coil covers' },
  { m: '^X_Headers', off: [0.55, 0.15, 0], mx: true },
  { m: '^X_Trans', off: [0, 0.36, 0.22], label: '6L80E', note: 'GM six-speed automatic' },
  { m: '^X_Driveshaft', off: [0, 0.05, 0.45] },
  { m: '^X_Rad_Cond', off: [0, 0.25, -1.08] },
  { m: '^X_Rad_Core', off: [0, 0.25, -0.82], label: 'Cooling', note: 'Mattson polished radiator, SPAL 16 in fan, condenser' },
  { m: '^X_Rad_Shroud', off: [0, 0.25, -0.62] },
  { m: '^X_Rad_Fan', off: [0, 0.25, -0.44] },
  { m: '^X_Frame', off: [0, -0.04, 0], label: 'Street Shop C2399 chassis', note: 'C7-based frame, sparkle silver' },
  { m: '^X_Susp', off: [0.42, 0, 0], mx: true, label: 'C7 suspension', note: 'QA1 coilovers, sway bars' },
  { m: '^X_Diff', off: [0, -0.1, 0.36], label: '8.8 differential', note: '3.17:1, billet cover, 33-spline axles' },
  { m: '^Wheel', off: [0.95, 0, 0], mx: true, label: 'Wheels, tyres, brakes', note: 'Schott 19 in / 20 in, Diamond Back redlines, GM Z51 brakes' },
  { m: '^X_Tank', off: [0, -0.05, 0.72], label: 'Fuel', note: 'Tank with in-tank pump, regulated feed' },
  { m: '^X_Steer', off: [0, 0.3, -0.36], label: 'Steering', note: 'Flaming River rack, chrome tilt column' },
  { m: '^X_Battery', off: [0.5, 1.05, 0], label: 'Battery', note: 'Optima RedTop' },
  { m: '^X_Booster', off: [-0.5, 1.05, 0], label: 'Brake booster', note: 'Electric booster, electric parking brake' },
  { m: '^X_Exh', off: [0.72, -0.05, 0], mx: true, label: 'Side exhaust', note: 'HighFlo sidepipes, ceramic headers, polished covers' },
];

window.SITE = {
  // bump when the site or models change so browsers fetch fresh copies
  version: '15',
  brand: {
    name: 'Custom Classic Cars',
    navMark: 'CUSTOM CLASSIC',
    wordmark: { wide: ['CLASSIC'], tall: ['CUSTOM', 'CLASSIC'] },
    footer: 'Custom Classic Cars · Classic Corvette builds',
  },

  hero: {
    headline: 'Classic Corvettes. Modern builds.',
    sideLeft: ['Custom Classic Cars', 'Corvette builds'],
    sideRight: ['1958 · 1963 · 1965', 'Sold at Barrett-Jackson'],
    cta: 'Ask about a build',
    cue: 'Scroll to inspect',
  },

  nav: [
    { label: 'Builds', href: '#split63' },
    { label: 'Film', href: '#film' },
    { label: 'Barrett-Jackson', href: '#auction' },
    { label: 'Garage', href: '#garage' },
  ],
  film: {
    kicker: 'Feature · 3D film',
    title: '1963 Split-Window Restomod',
    body: 'Watch the 1963 split-window come together from its build book: the Street Shop chassis, LS3 and 6L80E, Mattson cooling, Z51 brakes, Schott wheels on redline tyres, then the body, glass and red leather cabin.',
    src: 'assets/film/ccc-1963-split-window.mp4',
    poster: 'assets/film/ccc-1963-split-window.webp',
    caption: 'Original 3D animation of the 1963 split-window restomod, made from the build book. Sound on for the score.',
    specs: [['Engine', 'GM LS3 6.2 L'], ['Transmission', '6L80E 6-speed auto'], ['Brakes', 'GM Z51'], ['Wheels', 'Schott 19 in / 20 in'], ['Interior', 'Red leather']],
  },
  navCta: { label: 'Ask about a build', href: '#enquire' },

  /* One scroll section per build, in this order. `car` sets the 3D model:
     model: split63 | roadster63 | roadster65 | conv58
     wheel: multi | five | wire | dish
     Colours are hex; metal/rough/clear/ccr tune the paint finish. */
  builds: [
    {
      id: 'split63', year: '1963', name: '1963 Corvette Split-Window Coupe',
      title: 'The split window.',
      body: 'The one-year-only 1963 split rear window, finished in metallic gray over a caramel tan interior. Polished five-spoke wheels, red-line tires, red brake calipers and side exhaust.',
      specs: [['Body', 'Coupe'], ['Paint', 'Metallic gray'], ['Interior', 'Caramel tan']],
      photos: ['split63-1', 'split63-2', 'split63-3'],
      car: { model: 'split63', gltf: 'assets/split63.gltf.json', explode: SPLIT63_EXPLODE, paint: '#6a6e74', metal: .35, rough: .3, interior: '#b26e34', wheel: 'five', tailInner: true, tyreStripe: '#b3121b', caliper: '#c0141c', sidepipes: true, glow: '#ffb070' },
    },
    {
      id: 'roadster63', year: '1963', name: '1963 Corvette Roadster',
      title: 'Slate gray, deep red.',
      body: 'A complete restoration: 540 hp 6.2-liter V8, four-speed automatic, Corvette C7 suspension and brakes on an Art Morrison-railed frame, in custom slate gray over a deep red interior.',
      specs: [['Engine', '540 hp V8'], ['Transmission', '4-speed auto'], ['Suspension', 'C7 IRS']],
      photos: ['roadster63-1'],
      details: {
        summary: 'This custom second-generation 1963 Chevrolet Corvette convertible has undergone a complete restoration.',
        groups: [
          ['Engine & drivetrain', ['6.2-liter V8, 540 hp', 'GM 4L65E 4-speed automatic transmission, rated to 650 hp', 'Polished 8-stack air intake and finned valve covers', 'Engine bay smoothed, with polished accent finishes throughout']],
          ['Chassis & brakes', ['Street Shop frame with Art Morrison rails, powder-coated in Accent Silver', 'New Corvette C7 suspension all around, with independent rear suspension', 'Multi-position adjustable coilovers for adjustable ride height', 'Corvette C7 brakes with 14-inch slotted rotors']],
          ['Wheels & tires', ['Corvette 19-inch wheels all round', 'Diamond Back performance red-line tires']],
          ['Body', ['Stripped to the fiberglass and refinished in custom slate gray', 'Wider rear arches', 'New glass, exterior chrome, weatherstripping and exterior trim throughout', 'New matching Coffman Corvette soft-top']],
          ['Interior', ['Custom deep red interior by Jay\u2019s Hot Rod Upholstery', 'Form-fitting, low-profile contoured seats', 'Classic instrument gauges and clock']],
          ['Comfort & electrics', ['Vintage Air heat and A/C', 'Power steering', 'Power hood', 'Power windows', 'Electric power brakes', 'E-Stopp emergency brake', 'Remote battery cut-off', 'Retro-look Bluetooth stereo for wireless iPhone or Android connection']],
        ],
      },
      car: { gltf: 'assets/roadster63.gltf.json', model: 'roadster63', paint: '#4a4e55', metal: .35, rough: .3, interior: '#6e0d12', wheel: 'multi', tyreStripe: '#b3121b', caliper: '#c0141c', sidepipes: true, rearFlare: true, glow: '#ff6a5a' },
    },
    {
      id: 'blue65', year: '1965', name: '1965 Corvette Roadster · Blue',
      title: 'Satin blue, wire spokes.',
      body: 'A 1965 roadster in satin light blue, with spoke wheels and knock-off style centers, red calipers, pinstripe tires and side exhaust.',
      specs: [['Body', 'Roadster'], ['Paint', 'Satin blue'], ['Wheels', 'Wire spoke']],
      photos: ['blue65-1'],
      car: { gltf: 'assets/blue65.gltf.json', model: 'roadster65', paint: '#a8bdd8', metal: .3, rough: .42, clear: .3, ccr: .35, interior: '#d9d2c2', wheel: 'wire', tyreStripe: '#ececec', caliper: '#c0141c', sidepipes: true, glow: '#bcd6ff' },
    },
    {
      id: 'white65', year: '1965', name: '1965 Corvette Roadster · White & Teal',
      title: 'White with a teal stinger.',
      body: 'A 1965 roadster in white with a teal stinger hood stripe, teal interior and teal-stripe tires to match. Spoke wheels and side exhaust.',
      specs: [['Body', 'Roadster'], ['Paint', 'White / teal'], ['Interior', 'Teal']],
      photos: ['white65-1'],
      car: { gltf: 'assets/white65.gltf.json', model: 'roadster65', paint: '#e3e6e5', metal: .1, rough: .3, sec: '#2fb5a3', stinger: true, interior: '#33b8a6', wheel: 'wire', tyreStripe: '#3cc8b4', caliper: '#2fb5a3', sidepipes: true, glow: '#5cf2dc' },
    },
    {
      id: 'conv58', year: '1958', name: '1958 Corvette Convertible',
      title: 'Quad lamps and coves.',
      body: 'A 1958 convertible in blue with silver side coves and a cream interior. Quad headlamps, chrome wheels and wide whitewall tires.',
      specs: [['Body', 'Convertible'], ['Paint', 'Blue / silver'], ['Interior', 'Cream']],
      photos: ['conv58-1'],
      car: { gltf: 'assets/conv58.gltf.json', model: 'conv58', paint: '#6e9bd8', metal: .55, rough: .24, sec: '#b9bdc3', interior: '#ebe3cf', wheel: 'dish', tyreStripe: '#f2f0ea', whitewall: true, glow: '#9cc4ff' },
    },
    {
      id: 'green60', year: '1960', name: '1960 Corvette Custom Convertible',
      title: 'Green, cream, no reserve.',
      body: 'A 1960 stripped to the fiberglass and refinished in a custom green inspired by Cascade Green Metallic, over a cream interior. 540 hp 6.2-liter V8, six-speed automatic, Coffman chassis with full C7 suspension. On the docket for Barrett-Jackson Scottsdale 2027, no reserve.',
      specs: [['Engine', '540 hp V8'], ['Transmission', '6-speed auto'], ['Auction', 'Scottsdale']],
      photos: [],
      preview: 'green60-r',
      previewTag: '3D model',
      link: { href: 'https://www.barrett-jackson.com/2027-scottsdale/docket/vehicle/1960-chevrolet-corvette-custom-convertible-304011', label: 'Barrett-Jackson listing' },
      details: {
        summary: 'Custom 1960 Chevrolet Corvette convertible, listed for the Barrett-Jackson 2027 Scottsdale auction with no reserve.',
        groups: [
          ['Engine & drivetrain', ['New 6.2-liter V8, 540 hp', 'GM 6L80E 6-speed automatic transmission', 'Polished sheet-metal intake and Coffman Corvette script valve covers', 'Smoothed, polished engine bay']],
          ['Chassis & brakes', ['Coffman Corvette chassis, powder-coated in Accent Silver', 'Full Corvette C7 suspension with independent rear suspension', 'Multi-position adjustable coilovers for ride height', 'C7 brakes with slotted rotors', 'Power steering and boosted brakes']],
          ['Wheels & tires', ['Schott C10 19x8 wheels, polished and silver ceramic', 'Diamond Back performance white-line tires']],
          ['Body', ['Stripped to the fiberglass and refinished in custom green, a modern take on Cascade Green Metallic', 'New glass, chrome, weatherstripping and trim', 'New Coffman cream soft-top', 'Actuated power hood']],
          ['Interior', ['Cream interior with contoured seating', 'Dakota Digital gauges']],
          ['Comfort & electrics', ['Vintage Air climate control', 'Power windows', 'Remote battery cut-off switch', 'Modern stereo with wireless iPhone and Android connection']],
        ],
      },
      car: { gltf: 'assets/green60.gltf.json', top: true, model: 'conv58', paint: '#86ad93', metal: .5, rough: .26, sec: '#b4b9b3', interior: '#efe4cc', wheel: 'dish', tyreStripe: '#f2f0ea', whitewall: true, glow: '#b6ffd0' },
    },
  ],

  band: ['1958', '1960', '1963', '1965', 'Corvette'],

  // settings the cars can be shown in (first is the default)
  scenes: [{ id: 'studio', label: 'Studio' }, { id: 'lake', label: 'Lakeside' }, { id: 'shop', label: 'Workshop' }],

  auction: {
    title: 'Built here. Sold at Barrett-Jackson.',
    body: 'Our builds are sold at Barrett-Jackson collector car events. Get in touch to ask about a car or the next auction.',
    cta: 'Ask about a build',
  },

  garage: { title: 'The garage', viewLabel: 'View in 3D', photosLabel: 'Photos', sheetLabel: 'Build sheet' },

  enquiry: {
    title: 'Ask about a build',
    // Where the form POSTs (JSON). While null the form validates but sends
    // nothing and says so plainly. Set to a real endpoint to make it live.
    endpoint: null,
    fields: [
      { name: 'name', label: 'Name', type: 'text', required: true, autocomplete: 'name' },
      { name: 'email', label: 'Email', type: 'email', required: true, autocomplete: 'email' },
      { name: 'phone', label: 'Phone', type: 'tel', required: false, autocomplete: 'tel' },
      { name: 'car', label: 'Which car?', type: 'select', required: false, options: 'builds' },
      { name: 'message', label: 'Message', type: 'textarea', required: true },
    ],
    otherOption: 'A new build / something else',
    submit: 'Send',
    sending: 'Sending…',
    success: 'Thanks. Your message has been sent.',
    error: 'Something went wrong and your message was not sent. Please try again.',
    notConnected: 'This form is not connected to an inbox yet, so nothing was sent. (Set enquiry.endpoint in config.js.)',
  },

  photoDir: 'photos/',
  assets: { fallback: 'assets/car-fallback.webp' },
};
