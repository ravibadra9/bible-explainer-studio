export type Layer = {
  src: string | null; aspect: number; label: string; role: string; kind: string; x: number; feetY: number; h: number;
  flip: boolean; enter: string; enterFrame: number; exitFrame?: number | null; motion: string; blur: number;
  parent?: number | null; rot?: number; style?: string | null; talk?: number[]; builtin?: string | null;
  cross?: number | null; poses?: { src: string; aspect: number; frame: number }[]; color?: string; alpha?: number; ghost?: boolean; aura?: boolean; silhouette?: boolean; clip?: [number, number] | null;
  tintColor?: string | null; tintFrame?: number | null; fillFrame?: number | null; pixelate?: number | null; skew?: number | null;
};
export type Tile = { src: string | null; label: string; frame: number };
export type TextBlock = {
  style: string; text: string; ref?: string; highlight?: string[]; anim: string; frame: number; x: number; y: number;
  rot?: number; behind?: boolean; above?: string; sub?: string; tone?: string; build?: number[]; exitFrame?: number | null;
  exit?: string; trait?: string; edge?: string; size?: string; original?: string; translit?: string; defs?: string[];
  tiles?: Tile[]; emote?: string; case?: string; subTone?: string; plain?: boolean; shape?: string; strikeTo?: string; number?: number; items?: string[]; itemFrames?: number[]; traits?: string[]; to?: number;
  letters?: string; focus?: number | null; values?: number[]; y2?: number; fromN?: number; r?: number; point?: [number, number] | null; points?: [string, number, number][];
};
export type Connector = { type: string; from: [number, number]; to: [number, number]; frame: number; label?: string;
  icon?: string | null; iconAspect?: number; travel?: number };
export type SceneT = {
  id: string; from: number; dur: number; world: string; grade: string | null;
  camera: { move: string; amount: number; frame?: { x: number; y: number; zoom: number } | null };
  transitionIn: string; exitTransition?: string | null; mask?: string | null; freezePrev?: boolean;
  layers: Layer[]; texts: TextBlock[]; connectors: Connector[]; focus: { frame: number; blur: number; grey: number } | null;
  words: [string, number, number][]; speaker: string; hud?: boolean;
  lens?: { frame: number; dur: number; from: [number, number]; to: [number, number]; r: number; zoom: number } | null;
};
export type Chapter = { title: string; number?: number; from: number; to: number; icon?: string | null };
export type Timeline = {
  fps: number; width: number; height: number; durationInFrames: number; title: string; scenes: SceneT[];
  logo: { src: string; corner: string; widthPct: number; opacity: number; marginPct: number; x?: number | null; y?: number | null } | null;
  audio: string | null; estimatedTiming: boolean; chapters?: Chapter[]; letterbox?: boolean;
};
