import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig } from "remotion";

export const MeshBackdrop: React.FC<{
  accentHex: string;
  preset: string;
  vignette: number;
}> = ({ accentHex, preset, vignette }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const drift = interpolate(frame, [0, Math.max(1, durationInFrames)], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const orb1X = 25 + Math.sin(drift * Math.PI * 2) * 18;
  const orb1Y = 26 + Math.cos(drift * Math.PI * 2) * 10;
  const orb2X = 75 - Math.sin(drift * Math.PI * 2) * 16;
  const orb2Y = 70 - Math.cos(drift * Math.PI * 2) * 12;

  const isRetro = preset === "retro-arcade" || preset === "cyber-hud";
  const isWarm = preset === "chalk-sketch" || preset === "gradient-wave";
  const baseBg = isWarm ? "#141013" : "#070910";

  return (
    <AbsoluteFill style={{ backgroundColor: baseBg, overflow: "hidden" }}>
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: `radial-gradient(circle at ${orb1X}% ${orb1Y}%, ${accentHex}40 0%, transparent 55%),
                       radial-gradient(circle at ${orb2X}% ${orb2Y}%, #38bdf82c 0%, transparent 52%)`,
        }}
      />
      {isRetro && (
        <div
          style={{
            position: "absolute",
            inset: 0,
            backgroundImage: `linear-gradient(${accentHex}18 1px, transparent 1px), linear-gradient(90deg, ${accentHex}18 1px, transparent 1px)`,
            backgroundSize: "48px 48px",
            opacity: 0.55,
          }}
        />
      )}
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: `radial-gradient(circle at 50% 50%, transparent 48%, rgba(0,0,0,${Math.min(0.85, vignette + 0.2)}) 100%)`,
          pointerEvents: "none",
        }}
      />
    </AbsoluteFill>
  );
};
