import React from "react";
import { AbsoluteFill, Audio, Series, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { FrameCastInputProps } from "./types";
import { MeshBackdrop } from "./components/MeshBackdrop";
import { SceneContent } from "./components/SceneContent";
import { KineticCaptions } from "./components/KineticCaptions";

export const FrameCastReel: React.FC<FrameCastInputProps> = ({
  style,
  shots,
  words,
  audio_asset,
  safe_zone_hud,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const tSec = frame / fps;

  // Determine active shot's Vision-QA safe caption zone
  let acc = 0;
  let activeZone: "top" | "middle" | "bottom" = "bottom";
  for (const s of shots) {
    if (tSec >= acc && tSec < acc + s.duration_seconds) {
      activeZone = s.caption_zone || "bottom";
      break;
    }
    acc += s.duration_seconds;
  }

  const isLetterbox = style.caption_preset === "cinematic-letterbox";

  return (
    <AbsoluteFill>
      <MeshBackdrop
        accentHex={style.accent_hex}
        preset={style.caption_preset}
        vignette={style.vignette}
      />

      <Series>
        {shots.map((shot) => {
          const frames = Math.max(15, Math.round(shot.duration_seconds * fps));
          return (
            <Series.Sequence key={shot.index} durationInFrames={frames}>
              <SceneContent shot={shot} style={style} />
            </Series.Sequence>
          );
        })}
      </Series>

      {isLetterbox && (
        <>
          <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: "9%", background: "#050508" }} />
          <div style={{ position: "absolute", bottom: 0, left: 0, right: 0, height: "9%", background: "#050508" }} />
        </>
      )}

      <KineticCaptions words={words} style={style} zone={activeZone} />

      {safe_zone_hud && (
        <AbsoluteFill style={{ pointerEvents: "none" }}>
          <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: "12%", background: "rgba(239,68,68,0.22)", borderBottom: "2px dashed #ef4444" }} />
          <div style={{ position: "absolute", bottom: 0, left: 0, right: 0, height: "21%", background: "rgba(239,68,68,0.22)", borderTop: "2px dashed #ef4444" }} />
        </AbsoluteFill>
      )}

      {audio_asset ? <Audio src={staticFile(audio_asset)} /> : null}
    </AbsoluteFill>
  );
};
