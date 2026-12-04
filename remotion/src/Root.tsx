import React from "react";
import { CalculateMetadataFunction, Composition } from "remotion";
import { FrameCastReel } from "./FrameCastReel";
import { FrameCastInputProps } from "./types";

const defaultProps: FrameCastInputProps = {
  title: "FrameCast Preview",
  idea: "Sample product showcase",
  style: {
    name: "Glassmorphism SaaS",
    slug: "glassmorphism-saas",
    fps: 30,
    width: 720,
    height: 1280,
    transition: "crossfade",
    accent_hex: "#60A5FA",
    primary_color: "#F8FAFC",
    bg_color: "#090D16CC",
    caption_preset: "glass-card",
    words_per_line: 3,
    uppercase: false,
    vignette: 0.25,
  },
  shots: [
    {
      index: 0,
      role: "hook",
      scene_type: "hero_reveal",
      duration_seconds: 2.5,
      narration: "Stop scrolling — look at this matte-black espresso setup.",
      headline: "Cafe Crema At Home",
      subtext: "9-Bar Smart Extraction",
      callouts: [],
      camera_motion: "push_in",
      overlay_label: "HOOK",
      caption_zone: "bottom",
    },
    {
      index: 1,
      role: "body",
      scene_type: "feature_callout",
      duration_seconds: 2.8,
      narration: "Brushed copper accents meet thirty-second precision heating.",
      headline: "Built For Morning Rituals",
      subtext: "",
      callouts: ["Brushed Copper Accents", "30s Precision Heat", "Matte Basalt Finish"],
      camera_motion: "pan_right",
      overlay_label: "FEATURES",
      caption_zone: "bottom",
    },
    {
      index: 2,
      role: "proof",
      scene_type: "metric_proof",
      duration_seconds: 2.5,
      narration: "Real nine-bar pressure in thirty seconds flat.",
      headline: "Cafe-Grade Extraction",
      subtext: "",
      callouts: [],
      metric_value: "9 BAR",
      metric_label: "PRECISION PRESSURE",
      camera_motion: "ken_burns",
      overlay_label: "PROOF",
      caption_zone: "bottom",
    },
  ],
  words: [],
  safe_zone_hud: false,
};

const calculateMetadata: CalculateMetadataFunction<FrameCastInputProps> = ({ props }) => {
  const fps = props.style?.fps || 30;
  const totalSeconds = (props.shots || []).reduce(
    (acc, s) => acc + Math.max(0.5, s.duration_seconds || 2),
    0
  );
  return {
    durationInFrames: Math.max(30, Math.round(totalSeconds * fps)),
    fps,
    width: props.style?.width || 720,
    height: props.style?.height || 1280,
  };
};

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="FrameCastReel"
      component={FrameCastReel}
      durationInFrames={240}
      fps={30}
      width={720}
      height={1280}
      defaultProps={defaultProps}
      calculateMetadata={calculateMetadata}
    />
  );
};
