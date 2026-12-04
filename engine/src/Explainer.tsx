import React from "react";
import { AbsoluteFill, Audio, Img, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { interpolate } from "./safe";
import { Scene } from "./Scene";
import type { Timeline } from "./types";
import { TITLE_FONT } from "./fonts";
import "./fonts";

const DISSOLVE = 12; // frames of overlap for a dissolve (≈0.4 s, measured 0.3–0.6 s)

/** Chapter HUD, as in the reference: the chapter name faint at the top centre, the chapter medallion top-left. */
const ChapterHud: React.FC<{ tl: Timeline; W: number; H: number }> = ({ tl, W, H }) => {
  const f = useCurrentFrame();
  const ch = (tl.chapters || []).find((c) => f >= c.from && f < c.to);
  if (!ch) return null;
  const scene = tl.scenes.find((s) => f >= s.from && f < s.from + s.dur);
  if (scene && scene.hud === false) return null;
  const u = H / 1080;
  const k = interpolate(f - ch.from, [0, 15], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <div style={{ position: "absolute", top: 18 * u, left: 0, width: W, textAlign: "center", opacity: 0.55 * k,
        fontFamily: TITLE_FONT, fontWeight: 800, fontSize: 22 * u, letterSpacing: 4 * u, color: "white",
        textShadow: "0 1px 3px rgba(0,0,0,0.6)" }}>— {ch.title.toUpperCase()} —</div>
      {ch.icon ? (
        <div style={{ position: "absolute", top: 22 * u, left: 26 * u, width: 92 * u, height: 92 * u, borderRadius: "50%", overflow: "hidden",
          border: `${5 * u}px solid #EF9D17`, boxShadow: "0 4px 10px rgba(0,0,0,0.4)", opacity: k, transform: `scale(${0.6 + 0.4 * k})`, background: "#222" }}>
          <Img src={staticFile(ch.icon)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

export const Explainer: React.FC<{ timeline: Timeline | null }> = ({ timeline }) => {
  const { width: W, height: H } = useVideoConfig(); // everything is in frame fractions, so any size works
  if (!timeline) return <AbsoluteFill style={{ background: "#111" }} />;
  const { logo } = timeline;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {timeline.scenes.map((s, i) => {
        const pre = s.from <= 0 ? 0 : s.transitionIn === "dissolve" ? DISSOLVE : s.transitionIn === "slide_down" ? 7 : 0;
        return (
          <Sequence key={s.id} from={s.from - pre} durationInFrames={s.dur + pre} name={s.id}>
            <Scene scene={s} prev={i > 0 ? timeline.scenes[i - 1] : null} W={W} H={H} fps={timeline.fps} pre={pre} />
          </Sequence>
        );
      })}
      {timeline.letterbox ? (
        // cinematic bars (reference V6), 2.39:1 inside 16:9
        <>
          <div style={{ position: "absolute", left: 0, top: 0, width: W, height: H * 0.128, background: "#000" }} />
          <div style={{ position: "absolute", left: 0, bottom: 0, width: W, height: H * 0.128, background: "#000" }} />
        </>
      ) : null}
      <ChapterHud tl={timeline} W={W} H={H} />
      {logo ? (
        <Img
          src={staticFile(logo.src)}
          style={{
            position: "absolute", width: (logo.widthPct / 100) * W, opacity: logo.opacity,
            // free position (Render Tool drag & drop): x, y = top-left corner as a fraction of the frame
            ...(logo.x != null && logo.y != null
              ? { left: logo.x * W, top: logo.y * H }
              : {
                  [logo.corner.includes("top") ? "top" : "bottom"]: (logo.marginPct / 100) * H,
                  [logo.corner.includes("right") ? "right" : "left"]: (logo.marginPct / 100) * W,
                }),
          }}
        />
      ) : null}
      {timeline.audio ? <Audio src={staticFile(timeline.audio)} /> : null}
    </AbsoluteFill>
  );
};
