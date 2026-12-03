import React from "react";
import { Composition, staticFile } from "remotion";
import { Explainer } from "./Explainer";
import type { Timeline } from "./types";

// The public folder is the project's build/ folder (passed with --public-dir); timeline.json lives there.
export const Root: React.FC = () => (
  <Composition
    id="Explainer"
    component={Explainer}
    width={1920}
    height={1080}
    fps={30}
    durationInFrames={300}
    defaultProps={{ timeline: null as Timeline | null }}
    calculateMetadata={async ({ props }) => {
      const tl: Timeline = props.timeline ?? (await (await fetch(staticFile("timeline.json"))).json());
      return {
        props: { timeline: tl },
        durationInFrames: Math.max(1, tl.durationInFrames),
        fps: tl.fps,
        width: tl.width,
        height: tl.height,
      };
    }}
  />
);
