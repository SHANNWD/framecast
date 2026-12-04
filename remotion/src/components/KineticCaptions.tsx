import React from "react";
import { AbsoluteFill, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { StyleProp, WordTimingProp } from "../types";

export const KineticCaptions: React.FC<{
  words: WordTimingProp[];
  style: StyleProp;
  zone: "top" | "middle" | "bottom";
}> = ({ words, style, zone }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const tSec = frame / fps;

  if (!words.length) return null;

  const step = Math.max(1, style.words_per_line || 3);
  let activeChunk: WordTimingProp[] | null = null;
  for (let i = 0; i < words.length; i += step) {
    const chunk = words.slice(i, i + step);
    const start = chunk[0].start;
    const end = chunk[chunk.length - 1].end + 0.12;
    if (tSec >= start && tSec <= end) {
      activeChunk = chunk;
      break;
    }
  }

  if (!activeChunk) return null;

  const topPos = zone === "top" ? "16%" : zone === "middle" ? "46%" : "70%";
  const accent = style.accent_hex || "#FFD60A";
  const isMono = style.caption_preset === "typewriter-mono" || style.caption_preset === "cyber-hud";
  const isSerif = style.caption_preset === "minimal-serif" || style.caption_preset === "editorial-quote";

  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <div
        style={{
          position: "absolute",
          top: topPos,
          left: "6%",
          right: "6%",
          display: "flex",
          flexWrap: "wrap",
          justifyContent: "center",
          gap: 12,
          fontFamily: isMono
            ? "ui-monospace, monospace"
            : isSerif
              ? "Georgia, serif"
              : "Inter, Segoe UI, sans-serif",
        }}
      >
        <div
          style={{
            display: "inline-flex",
            flexWrap: "wrap",
            justifyContent: "center",
            gap: 12,
            padding: "12px 22px",
            borderRadius: 18,
            backgroundColor:
              style.caption_preset === "glass-card"
                ? "rgba(255, 255, 255, 0.14)"
                : "rgba(8, 10, 18, 0.78)",
            border:
              style.caption_preset === "glass-card"
                ? "1.5px solid rgba(255,255,255,0.32)"
                : `1.5px solid ${accent}55`,
          }}
        >
          {activeChunk.map((w, idx) => {
            const isActive = tSec >= w.start && tSec <= w.end;
            const pop = isActive
              ? spring({
                  frame: Math.max(0, Math.round((tSec - w.start) * fps)),
                  fps,
                  config: { damping: 11, stiffness: 240 },
                })
              : 0;
            const scale = isActive ? 1 + 0.12 * pop : 1;
            const text = style.uppercase ? w.word.toUpperCase() : w.word;
            return (
              <span
                key={`${idx}-${w.word}`}
                style={{
                  fontSize: 44,
                  fontWeight: 900,
                  lineHeight: 1.15,
                  transform: `scale(${scale})`,
                  color: isActive ? accent : style.primary_color || "#FFFFFF",
                  textShadow: "0 4px 14px rgba(0, 0, 0, 0.75)",
                }}
              >
                {text}
              </span>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};
