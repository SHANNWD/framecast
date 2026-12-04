export type SceneType =
  | "hero_reveal"
  | "feature_callout"
  | "detail_zoom"
  | "metric_proof"
  | "editorial_quote"
  | "cta_end";

export interface WordTimingProp {
  word: string;
  start: number;
  end: number;
}

export interface ShotProp {
  index: number;
  role: string;
  scene_type: SceneType;
  duration_seconds: number;
  narration: string;
  headline: string;
  subtext: string;
  callouts: string[];
  metric_value?: string | null;
  metric_label?: string | null;
  camera_motion: string;
  overlay_label?: string | null;
  caption_zone: "top" | "middle" | "bottom";
  image_asset?: string | null;
}

export interface StyleProp {
  name: string;
  slug: string;
  fps: number;
  width: number;
  height: number;
  transition: string;
  accent_hex: string;
  primary_color: string;
  bg_color: string;
  caption_preset: string;
  words_per_line: number;
  uppercase: boolean;
  vignette: number;
}

export type FrameCastInputProps = {
  title: string;
  idea: string;
  style: StyleProp;
  shots: ShotProp[];
  words: WordTimingProp[];
  audio_asset?: string | null;
  safe_zone_hud?: boolean;
};
