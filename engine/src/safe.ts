// Crash guard for plans from any agent (2026-12-05): Remotion's interpolate() throws when the input range is not
// strictly increasing (e.g. a morph moment on the same frame as its start gave [0, 8, -4, 6] and killed a render
// section). This wrapper nudges each point to be at least 0.001 after the one before, so an odd timing gives a
// slightly odd animation instead of a failed render. NaN points become the previous point + 0.001.
import { interpolate as rInterpolate } from "remotion";

type Opts = Parameters<typeof rInterpolate>[3];
export const interpolate = (input: number, inputRange: readonly number[], outputRange: readonly number[], options?: Opts): number => {
  let ok = true;
  for (let i = 0; i < inputRange.length; i++) {
    if (!Number.isFinite(inputRange[i]) || (i > 0 && !(inputRange[i] > inputRange[i - 1]))) {
      ok = false;
      break;
    }
  }
  if (ok) return rInterpolate(input, inputRange, outputRange, options) as number;
  const fixed: number[] = [];
  for (let i = 0; i < inputRange.length; i++) {
    const v = Number.isFinite(inputRange[i]) ? inputRange[i] : (fixed[i - 1] ?? 0) + 0.001;
    fixed.push(i > 0 && v <= fixed[i - 1] ? fixed[i - 1] + 0.001 : v);
  }
  return rInterpolate(Number.isFinite(input) ? input : 0, fixed, outputRange, options) as number;
};
