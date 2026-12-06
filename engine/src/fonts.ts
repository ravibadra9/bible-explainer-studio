import { loadFont as loadMontserrat } from "@remotion/google-fonts/Montserrat";
import { loadFont as loadInter } from "@remotion/google-fonts/Inter";
import { loadFont as loadCaveat } from "@remotion/google-fonts/Caveat";
import { loadFont as loadPlayfair } from "@remotion/google-fonts/PlayfairDisplay";

export const TITLE_FONT = loadMontserrat("normal", { weights: ["700", "800", "900"], subsets: ["latin"] }).fontFamily;
export const BODY_FONT = loadInter("normal", { weights: ["500", "600", "700"], subsets: ["latin"] }).fontFamily;
export const SERIF_FONT = loadPlayfair("normal", { weights: ["700", "900"], subsets: ["latin"] }).fontFamily;
export const HAND_FONT = loadCaveat("normal", { weights: ["600", "700"], subsets: ["latin"] }).fontFamily;
export const THIN_FONT = loadMontserrat("normal", { weights: ["300"], subsets: ["latin"] }).fontFamily; // Ref 10 quiet text (J18/J20)
