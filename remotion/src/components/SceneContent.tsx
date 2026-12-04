import React from "react";
import {
  AbsoluteFill,
  Img,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { ShotProp, StyleProp } from "../types";

const cardBackdrop = (preset: string, accentHex: string): React.CSSProperties => {
  if (preset === "retro-arcade" || preset === "comic-burst") {
    return {
      background: "rgba(12, 14, 22, 0.92)",
      border: `3px solid ${accentHex}`,
      boxShadow: `6px 6px 0px ${accentHex}`,
      borderRadius: preset === "retro-arcade" ? 6 : 16,
    };
  }
  if (preset === "glass-card") {
    return {
      background: "rgba(255, 255, 255, 0.10)",
      border: "1px solid rgba(255, 255, 255, 0.28)",
      backdropFilter: "blur(14px)",
      borderRadius: 22,
    };
  }
  if (preset === "cyber-hud") {
    return {
      background: "rgba(7, 15, 28, 0.84)",
      border: `1.5px solid ${accentHex}aa`,
      boxShadow: `0 0 24px ${accentHex}33`,
      borderRadius: 10,
    };
  }
  return {
    background: "rgba(15, 20, 32, 0.82)",
    border: `1.5px solid ${accentHex}66`,
    boxShadow: "0 20px 50px rgba(0, 0, 0, 0.45)",
    borderRadius: 20,
  };
};

export const SceneContent: React.FC<{
  shot: ShotProp;
  style: StyleProp;
}> = ({ shot, style }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const enter = spring({
    frame,
    fps,
    config: { damping: 14, stiffness: 170, mass: 0.85 },
  });

  const progress = interpolate(frame, [0, Math.max(1, durationInFrames - 1)], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const accent = style.accent_hex || "#FFD60A";
  const imgSrc = shot.image_asset ? staticFile(shot.image_asset) : null;
  const isMono = style.caption_preset === "typewriter-mono" || style.caption_preset === "cyber-hud";
  const isSerif = style.caption_preset === "minimal-serif" || style.caption_preset === "editorial-quote";
  const fontFamily = isMono
    ? "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
    : isSerif
      ? "Georgia, Cambria, Times New Roman, serif"
      : "Inter, Segoe UI, system-ui, sans-serif";

  const motionZoom =
    shot.scene_type === "detail_zoom"
      ? interpolate(progress, [0, 1], [1.35, 1.56], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })
      : shot.camera_motion === "pull_out"
        ? interpolate(progress, [0, 1], [1.14, 1.0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })
        : interpolate(progress, [0, 1], [1.0, 1.12], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  const panX =
    shot.camera_motion === "pan_left"
      ? interpolate(progress, [0, 1], [24, -24], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })
      : shot.camera_motion === "pan_right"
        ? interpolate(progress, [0, 1], [-24, 24], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })
        : 0;

  const badgeEnter = spring({
    frame: Math.max(0, frame - 4),
    fps,
    config: { damping: 14, stiffness: 190 },
  });

  const titleEnter = spring({
    frame: Math.max(0, frame - 7),
    fps,
    config: { damping: 15, stiffness: 165 },
  });

  const cardStyle = cardBackdrop(style.caption_preset, accent);

  return (
    <AbsoluteFill
      style={{
        padding: "13% 7% 23% 7%",
        display: "flex",
        flexDirection: "column",
        justifyContent: "space-between",
        fontFamily,
        color: "#F8FAFC",
      }}
    >
      {/* Top Role / Eyebrow Badge */}
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          opacity: badgeEnter,
          transform: `translateY(${(1 - badgeEnter) * -16}px)`,
        }}
      >
        <div
          style={{
            padding: "8px 18px",
            borderRadius: 999,
            backgroundColor: "rgba(10, 14, 24, 0.78)",
            border: `1.5px solid ${accent}`,
            fontSize: 22,
            fontWeight: 700,
            letterSpacing: "0.08em",
            textTransform: "uppercase",
            color: accent,
          }}
        >
          ● {shot.overlay_label || shot.role}
        </div>
        <div
          style={{
            fontSize: 18,
            color: "rgba(248, 250, 252, 0.65)",
            letterSpacing: "0.06em",
            fontWeight: 600,
          }}
        >
          0{shot.index + 1}
        </div>
      </div>

      {/* Main Scene Stage */}
      {shot.scene_type === "feature_callout" && (
        <div style={{ display: "flex", flexDirection: "column", gap: 22, flex: 1, justifyContent: "center" }}>
          {imgSrc && (
            <div
              style={{
                height: "44%",
                borderRadius: 24,
                overflow: "hidden",
                border: `2px solid ${accent}88`,
                boxShadow: `0 22px 60px rgba(0,0,0,0.55), 0 0 36px ${accent}22`,
                transform: `scale(${0.94 + 0.06 * enter})`,
              }}
            >
              <Img
                src={imgSrc}
                style={{
                  width: "100%",
                  height: "100%",
                  objectFit: "cover",
                  transform: `scale(${motionZoom}) translateX(${panX}px)`,
                }}
              />
            </div>
          )}
          <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
            {(shot.callouts.length > 0 ? shot.callouts : [shot.headline]).slice(0, 3).map((item, idx) => {
              const itemSpring = spring({
                frame: Math.max(0, frame - (8 + idx * 5)),
                fps,
                config: { damping: 14, stiffness: 185 },
              });
              return (
                <div
                  key={idx}
                  style={{
                    ...cardStyle,
                    padding: "16px 22px",
                    display: "flex",
                    alignItems: "center",
                    gap: 14,
                    opacity: itemSpring,
                    transform: `translateX(${(1 - itemSpring) * 48}px)`,
                  }}
                >
                  <span
                    style={{
                      width: 12,
                      height: 12,
                      borderRadius: "50%",
                      backgroundColor: accent,
                      boxShadow: `0 0 12px ${accent}`,
                      flexShrink: 0,
                    }}
                  />
                  <span style={{ fontSize: 30, fontWeight: 700, lineHeight: 1.2 }}>{item}</span>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {shot.scene_type === "metric_proof" && (
        <div style={{ display: "flex", flexDirection: "column", gap: 24, flex: 1, justifyContent: "center", alignItems: "center" }}>
          <div
            style={{
              ...cardStyle,
              width: "100%",
              padding: "36px 28px",
              textAlign: "center",
              transform: `scale(${0.86 + 0.14 * enter})`,
              opacity: enter,
            }}
          >
            <div style={{ fontSize: 22, letterSpacing: "0.14em", textTransform: "uppercase", color: accent, fontWeight: 700 }}>
              {shot.metric_label || "BENCHMARK PROOF"}
            </div>
            <div style={{ fontSize: 92, fontWeight: 900, lineHeight: 1.05, marginTop: 10, color: "#FFFFFF" }}>
              {shot.metric_value || "30s"}
            </div>
            <div style={{ fontSize: 28, color: "rgba(241, 245, 249, 0.85)", marginTop: 12, fontWeight: 600 }}>
              {shot.headline}
            </div>
          </div>
          {imgSrc && (
            <div
              style={{
                width: "76%",
                height: "28%",
                borderRadius: 20,
                overflow: "hidden",
                border: `1.5px solid ${accent}77`,
                opacity: titleEnter,
                transform: `translateY(${(1 - titleEnter) * 28}px)`,
              }}
            >
              <Img src={imgSrc} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${motionZoom})` }} />
            </div>
          )}
        </div>
      )}

      {shot.scene_type === "editorial_quote" && (
        <div style={{ display: "flex", flexDirection: "column", gap: 24, flex: 1, justifyContent: "center" }}>
          <div
            style={{
              ...cardStyle,
              padding: "34px 30px",
              borderLeft: `8px solid ${accent}`,
              opacity: titleEnter,
              transform: `translateY(${(1 - titleEnter) * 32}px)`,
            }}
          >
            <div style={{ fontSize: 44, fontWeight: 800, lineHeight: 1.18, color: "#FFFFFF" }}>
              “{shot.headline}”
            </div>
            {shot.subtext && (
              <div style={{ fontSize: 24, color: "rgba(226, 232, 240, 0.8)", marginTop: 16 }}>
                {shot.subtext}
              </div>
            )}
          </div>
          {imgSrc && (
            <div style={{ height: "34%", borderRadius: 18, overflow: "hidden", opacity: 0.88 }}>
              <Img src={imgSrc} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${motionZoom})` }} />
            </div>
          )}
        </div>
      )}

      {(shot.scene_type === "hero_reveal" ||
        shot.scene_type === "detail_zoom" ||
        shot.scene_type === "cta_end") && (
        <div style={{ display: "flex", flexDirection: "column", gap: 22, flex: 1, justifyContent: "center" }}>
          {imgSrc && (
            <div
              style={{
                height: shot.scene_type === "detail_zoom" ? "58%" : "52%",
                borderRadius: 26,
                overflow: "hidden",
                border: `2px solid ${accent}88`,
                boxShadow: `0 24px 64px rgba(0, 0, 0, 0.6), 0 0 42px ${accent}2a`,
                transform: `scale(${0.92 + 0.08 * enter})`,
              }}
            >
              <Img
                src={imgSrc}
                style={{
                  width: "100%",
                  height: "100%",
                  objectFit: "cover",
                  transform: `scale(${motionZoom}) translateX(${panX}px)`,
                }}
              />
            </div>
          )}
          <div
            style={{
              ...cardStyle,
              padding: "20px 24px",
              opacity: titleEnter,
              transform: `translateY(${(1 - titleEnter) * 26}px)`,
            }}
          >
            <div style={{ fontSize: 38, fontWeight: 800, lineHeight: 1.15, color: "#FFFFFF" }}>
              {shot.headline}
            </div>
            {shot.subtext && (
              <div style={{ fontSize: 22, color: accent, marginTop: 8, fontWeight: 600 }}>
                {shot.subtext}
              </div>
            )}
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};
