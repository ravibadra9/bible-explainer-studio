export type Layer = {
  src: string | null; aspect: number; label: string; role: string; kind: string; x: number; feetY: number; h: number;
  flip: boolean; enter: string; enterFrame: number; exitFrame?: number | null; motion: string; blur: number;
  parent?: number | null; rot?: number; style?: string | null; talk?: number[]; builtin?: string | null;
  cross?: number | null; poses?: { src: string; aspect: number; frame: number }[]; color?: string; alpha?: number; ghost?: boolean; aura?: boolean; silhouette?: boolean; clip?: [number, number] | null;
  tintColor?: string | null; tintFrame?: number | null; fillFrame?: number | null; pixelate?: number | null; skew?: number | null;
  /** Ref 10: J9 3D tilt [rotateY, rotateX] deg · J25 card flip to another picture · J30 echo trail */
  tilt3d?: [number, number] | null; flipTo?: { src: string; aspect: number; frame: number } | null; echo?: boolean;
};
export type Tile = { src: string | null; label: string; frame: number };
export type TextBlock = {
  style: string; text: string; ref?: string; highlight?: string[]; anim: string; frame: number; x: number; y: number;
  rot?: number; behind?: boolean; above?: string; sub?: string; tone?: string; build?: number[]; exitFrame?: number | null;
  exit?: string; trait?: string; edge?: string; size?: string; original?: string; translit?: string; defs?: string[];
  tiles?: Tile[]; emote?: string; case?: string; subTone?: string; plain?: boolean; shape?: string; strikeTo?: string; number?: number; items?: string[]; itemFrames?: number[]; traits?: string[]; to?: number;
  letters?: string; focus?: number | null; values?: number[]; y2?: number; fromN?: number; r?: number; point?: [number, number] | null; points?: [string, number, number][];
  codes?: string[]; icons?: string[]; crossAllFrame?: number | null; eqText?: string;
};
export type Connector = { type: string; from: [number, number]; to: [number, number]; frame: number; label?: string;
  icon?: string | null; iconAspect?: number; travel?: number };

export type MapCam = { lng: number; lat: number; zoom: number; pitch?: number; bearing?: number; frame?: number };
export type MapHighlight = {
  iso?: string; name?: string; color?: string; opacity?: number; outline?: string;
  frame?: number; exitFrame?: number | null; darkOthers?: boolean; flag?: string; flash?: boolean;
  /** D04: flag fill waves like cloth (default true when flag is set) */
  wave?: boolean;
  /** D80: country face — eyes on the shape, optional speech bubble */
  face?: { mood?: "worried" | "angry" | "look_right" | "happy"; bubble?: string; frame?: number; bubbleFrame?: number; size?: number };
  /** D03 diagonal stripes over the fill */
  hatch?: boolean | string;
  /** D05 shape lifts off the map as a slab with a shadow */
  lift?: boolean;
  /** D07 colour spreads out from a point: [lng, lat]; dur in frames */
  spread?: { from: [number, number]; dur?: number };
  /** L02 dark isolation: everything outside this shape goes dark; value = darkness 0..1 (default 0.82) */
  isolate?: boolean | number;
  /** D02 neon edge: glow width multiplier, pulses when > 0 */
  neon?: number;
};
export type MapCircle = { lng: number; lat: number; km: number; color?: string; label?: string; frame?: number; exitFrame?: number | null;
  style?: "radius" | "zone" | "rings" | "crosshair" };
export type MapLine = { lat?: number; lng?: number; label?: string; color?: string; dashed?: boolean; frame?: number; exitFrame?: number | null; glow?: boolean };
export type MapDots = { points: [number, number][]; color?: string; size?: number; frame?: number; stagger?: number; exitFrame?: number | null; labels?: string[] };
export type MapRoute = {
  points: [number, number][]; color?: string; width?: number; dashed?: boolean;
  frame?: number; dur?: number; glow?: boolean; exitFrame?: number | null;
  /** D25: arrowhead at the moving tip (invasion / march / move arrows) */
  arrow?: boolean;
  /** D21 arc: bend of the line (0.2–0.5 typical; negative bends the other way) */
  curve?: number;
};
export type MapPin = {
  lng: number; lat: number; label?: string; sub?: string; src?: string | null; flag?: string | null;
  shape?: "circle" | "hex"; color?: string; pulse?: boolean; frame?: number; exitFrame?: number | null;
  morph?: boolean; tilt?: number;
  icon?: string; eyes?: "worried" | "angry" | "look_right" | "happy"; bubble?: string;
  moveTo?: [number, number]; moveFrame?: number; moveDur?: number; num?: string; size?: number;
};
export type MapBracket = {
  from: [number, number]; to: [number, number]; label: string; color?: string; curve?: number; frame?: number;
};
export type MapSpec = {
  projection?: "globe" | "mercator";
  basemap?: "satellite" | "dark" | "satellite_dark" | "parchment" | "light" | "political" | "relief";
  darkMode?: boolean;
  darkFrame?: number;
  from: MapCam;
  to?: MapCam;
  waypoints?: MapCam[];
  ease?: "linear" | "inOut" | "out" | "in";
  highlights?: MapHighlight[];
  routes?: MapRoute[];
  pins?: MapPin[];
  brackets?: MapBracket[];
  circles?: MapCircle[];
  /** D16 custom zone shapes (D06 nested = several shapes, inner ones later); points [lng, lat] */
  shapes?: { points: [number, number][]; color?: string; edge?: string; opacity?: number; glow?: boolean; fog?: boolean; label?: string; frame?: number; exitFrame?: number | null }[];
  /** D15 street-grid glow drawn line by line inside bbox [w, s, e, n]; step in degrees; angle in degrees */
  grid?: { bbox: [number, number, number, number]; step?: number; angle?: number; color?: string; frame?: number; dur?: number };
  /** D24 triangulation: lines from one point to several places with km labels */
  triangulate?: { from: [number, number]; to: [number, number, string?][]; color?: string; frame?: number; unit?: "km" | "mi" | "both" };
  /** D26 force arrows pushing in on a point; dirs = degrees the arrows come FROM (0 = north) */
  forces?: { at: [number, number]; dirs?: number[]; colors?: string[]; labels?: string[]; frame?: number; out?: boolean }[];
  /** extra Natural Earth layers copied into build/geo by the resolver: graticule | plates | rivers | lakes */
  layers?: { name: "graticule" | "plates" | "rivers" | "lakes"; color?: string; frame?: number }[];
  /** D09 choropleth: ISO2/ISO3 → value; colours from lo to hi */
  choropleth?: { values: Record<string, number>; lo?: string; hi?: string; frame?: number; legend?: string };
  /** D11 time-zone stripes with an hour ruler */
  timezones?: { frame?: number; highlight?: number[] };
  lines?: MapLine[];
  dots?: MapDots[];
};

export type SceneT = {
  id: string; from: number; dur: number; world: string; grade: string | null;
  camera: { move: string; amount: number; frame?: { x: number; y: number; zoom: number } | null };
  transitionIn: string; exitTransition?: string | null; mask?: string | null; freezePrev?: boolean;
  layers: Layer[]; texts: TextBlock[]; connectors: Connector[]; focus: { frame: number; blur: number; grey: number } | null;
  words: [string, number, number][]; speaker: string; hud?: boolean;
  lens?: { frame: number; dur: number; from: [number, number]; to: [number, number]; r: number; zoom: number } | null;
  map?: MapSpec | null;
  captions?: boolean | { y?: number; size?: number; highlight?: boolean };
};
export type Chapter = { title: string; number?: number; from: number; to: number; icon?: string | null };
export type Timeline = {
  fps: number; width: number; height: number; durationInFrames: number; title: string; scenes: SceneT[];
  logo: { src: string; corner: string; widthPct: number; opacity: number; marginPct: number; x?: number | null; y?: number | null } | null;
  audio: string | null; estimatedTiming: boolean; chapters?: Chapter[]; letterbox?: boolean;
};
