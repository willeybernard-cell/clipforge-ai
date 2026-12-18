"use client";

import { useMemo, useState } from "react";
import { Check, ChevronDown, Clapperboard, Captions, Clock3, Film, MonitorPlay, Sparkles } from "lucide-react";

type ClipStyleId = "cinematic" | "podcast" | "educational" | "entertainment" | "motivational" | "commentary";
type CaptionStyleId = "gaming" | "kinetic" | "bold" | "minimal" | "karaoke" | "documentary";

const clipStyles: { id: ClipStyleId; name: string; description: string; guidance: string; tags: string[] }[] = [
  { id: "entertainment", name: "Entertainment & reactions", description: "Funny moments, reactions, surprises and memorable exchanges.", guidance: "Prioritise humorous exchanges, expressive reactions, unexpected turns, punchlines and high-energy moments. Keep the setup and payoff together; do not remove context that makes a joke or reaction understandable.", tags: ["Reactions", "Humour", "High energy"] },
  { id: "podcast", name: "Viral podcast", description: "Strong opinions, debates, revelations and conversational hooks.", guidance: "Find self-contained conversational moments with a strong opening, clear point of view, tension or a surprising insight. Preserve the speaker's complete thought and relevant response.", tags: ["Hooks", "Opinions", "Debate"] },
  { id: "cinematic", name: "Cinematic storytelling", description: "Emotional arcs, compelling narratives and meaningful payoffs.", guidance: "Select moments with a clear narrative progression, emotional change or satisfying payoff. Preserve pauses and story context where they add meaning.", tags: ["Story arc", "Emotion", "Payoff"] },
  { id: "educational", name: "Educational", description: "Practical explanations, tutorials, lessons and useful takeaways.", guidance: "Prioritise complete explanations that teach one useful idea. Include the question or context, key steps and conclusion when available.", tags: ["Lessons", "How-to", "Value"] },
  { id: "motivational", name: "Motivational", description: "Inspiring statements, personal lessons and persuasive moments.", guidance: "Find authentic, memorable encouragement or personal lessons with a clear message. Prefer specific stories and complete thoughts over isolated generic quotes.", tags: ["Inspiration", "Lessons", "Quotes"] },
  { id: "commentary", name: "News & commentary", description: "Important developments, analysis, arguments and reactions.", guidance: "Select clear, informative segments that explain a development or argument. Preserve attribution, qualifications and surrounding context; never turn speculation into fact.", tags: ["Analysis", "News", "Context"] },
];

const captionStyles: { id: CaptionStyleId; name: string; description: string; sample: string; className: string; guidance: string }[] = [
  { id: "gaming", name: "Gaming captions", description: "High-energy captions with punchy emphasis for gaming and reaction content.", sample: "THAT WAS INSANE!", className: "caption-preview-gaming", guidance: "Use bold, high-contrast sans-serif text; short phrase groups; white primary words with a bright lime accent on important words. Add subtle dark outline/shadow for readability. Keep captions clear of faces, HUD elements and platform controls." },
  { id: "kinetic", name: "Kinetic captions", description: "Animated word-by-word captions timed closely to speech.", sample: "WATCH THIS MOMENT", className: "caption-preview-kinetic", guidance: "Reveal words in sync with word timestamps, using restrained pop or scale animation. Emphasise selected keywords without making the whole sentence visually noisy." },
  { id: "bold", name: "Bold highlight", description: "Large bold subtitles with selected keywords highlighted.", sample: "MAKE IT COUNT", className: "caption-preview-bold", guidance: "Use large bold uppercase or sentence-case text with a consistent highlight colour for selected keywords. Keep line lengths short and contrast strong." },
  { id: "minimal", name: "Minimal subtitles", description: "Clean, understated subtitles for professional videos.", sample: "Keep it simple.", className: "caption-preview-minimal", guidance: "Use clean sentence-case subtitles, a restrained font weight and a subtle dark translucent backing only when needed. Avoid unnecessary animation." },
  { id: "karaoke", name: "Karaoke captions", description: "Word-by-word colour progression as the speaker talks.", sample: "FOLLOW EVERY WORD", className: "caption-preview-karaoke", guidance: "Highlight each word as it is spoken using word-level timestamps. Keep upcoming words visible where practical and use a clear active-word colour." },
  { id: "documentary", name: "Documentary captions", description: "Elegant, restrained subtitles for cinematic and interview content.", sample: "A moment worth remembering.", className: "caption-preview-documentary", guidance: "Use refined sentence-case typography, moderate size and stable lower-third placement. Prioritise readability and avoid distracting motion." },
];

const durations = ["15–30 seconds", "30–60 seconds", "60–90 seconds", "90–120 seconds", "Custom"];
const ratios = ["9:16", "1:1", "16:9"];

export type ClipGenerationConfig = {
  clipStyle: ClipStyleId;
  captionStyle: CaptionStyleId;
  duration: string;
  aspectRatio: string;
};

export default function ClipStyleSelector() {
  const [clipStyle, setClipStyle] = useState<ClipStyleId>("entertainment");
  const [captionStyle, setCaptionStyle] = useState<CaptionStyleId>("gaming");
  const [duration, setDuration] = useState("60–90 seconds");
  const [aspectRatio, setAspectRatio] = useState("9:16");
  const [customDuration, setCustomDuration] = useState("75");
  const [saved, setSaved] = useState(false);

  const selectedClip = clipStyles.find((style) => style.id === clipStyle)!;
  const selectedCaption = captionStyles.find((style) => style.id === captionStyle)!;
  const config = useMemo<ClipGenerationConfig>(() => ({ clipStyle, captionStyle, duration: duration === "Custom" ? `${customDuration} seconds` : duration, aspectRatio }), [clipStyle, captionStyle, duration, customDuration]);

  function saveConfiguration() {
    try {
      window.localStorage.setItem("clipforge-generation-config", JSON.stringify(config));
      setSaved(true);
    } catch {
      setSaved(false);
    }
  }

  return (
    <section id="clip-settings" className="mb-9 rounded-2xl border border-white/[0.08] bg-[#11111b] p-5 sm:p-7">
      <div className="mb-6 flex flex-col justify-between gap-3 sm:flex-row sm:items-start">
        <div>
          <div className="mb-2 flex items-center gap-2 text-xs font-medium text-violet-300"><Sparkles size={14} /> PERSONALISE YOUR OUTPUT</div>
          <h2 className="text-lg font-semibold text-white">Clipping & caption styles</h2>
          <p className="mt-1 max-w-2xl text-xs leading-5 text-zinc-500">Choose how AI should find moments and how subtitles should look. These are independent settings, so you can mix any combination.</p>
        </div>
        <span className="inline-flex w-fit items-center gap-1.5 rounded-full border border-emerald-400/15 bg-emerald-400/[0.07] px-3 py-1.5 text-[10px] font-medium text-emerald-200"><Check size={12} /> Your starting preset is selected</span>
      </div>

      <div className="mb-7">
        <div className="mb-3 flex items-center gap-2"><Clapperboard size={15} className="text-violet-300" /><h3 className="text-sm font-semibold text-zinc-100">1. Clipping style</h3></div>
        <div className="grid gap-2 sm:grid-cols-2 xl:grid-cols-3">
          {clipStyles.map((style) => {
            const active = clipStyle === style.id;
            return <button type="button" key={style.id} aria-pressed={active} onClick={() => { setClipStyle(style.id); setSaved(false); }} className={`style-option text-left ${active ? "style-option-active" : ""}`}>
              <span className="flex items-center justify-between gap-2"><span className="text-xs font-semibold text-zinc-100">{style.name}</span><span className={`grid h-4 w-4 place-items-center rounded-full border ${active ? "border-violet-300 bg-violet-400 text-[#100d18]" : "border-white/20 text-transparent"}`}><Check size={10} /></span></span>
              <span className="mt-1.5 block text-[11px] leading-4 text-zinc-500">{style.description}</span>
              <span className="mt-3 flex flex-wrap gap-1">{style.tags.map((tag) => <span key={tag} className="rounded-md bg-white/[0.05] px-1.5 py-1 text-[9px] text-zinc-400">{tag}</span>)}</span>
            </button>;
          })}
        </div>
        <div className="mt-3 rounded-lg border border-violet-400/15 bg-violet-400/[0.05] p-3">
          <div className="text-[10px] font-semibold uppercase tracking-wider text-violet-200">AI selection guidance</div>
          <p className="mt-1 text-xs leading-5 text-zinc-400">{selectedClip.guidance}</p>
        </div>
      </div>

      <div className="mb-7">
        <div className="mb-3 flex items-center gap-2"><Captions size={15} className="text-violet-300" /><h3 className="text-sm font-semibold text-zinc-100">2. Caption style</h3></div>
        <div className="grid gap-2 sm:grid-cols-2 xl:grid-cols-3">
          {captionStyles.map((style) => {
            const active = captionStyle === style.id;
            return <button type="button" key={style.id} aria-pressed={active} onClick={() => { setCaptionStyle(style.id); setSaved(false); }} className={`style-option ${active ? "style-option-active" : ""}`}>
              <span className="flex items-center justify-between gap-2 text-left"><span className="text-xs font-semibold text-zinc-100">{style.name}</span><span className={`grid h-4 w-4 place-items-center rounded-full border ${active ? "border-violet-300 bg-violet-400 text-[#100d18]" : "border-white/20 text-transparent"}`}><Check size={10} /></span></span>
              <span className={`caption-preview mt-3 flex min-h-14 items-center justify-center rounded-lg px-2 text-center ${style.className}`}>{style.sample}</span>
              <span className="mt-2 block text-[10px] leading-4 text-zinc-500">{style.description}</span>
            </button>;
          })}
        </div>
        <div className="mt-3 rounded-lg border border-white/[0.07] bg-white/[0.025] p-3">
          <div className="text-[10px] font-semibold uppercase tracking-wider text-zinc-400">Caption rendering guidance</div>
          <p className="mt-1 text-xs leading-5 text-zinc-400">{selectedCaption.guidance}</p>
        </div>
      </div>

      <div className="grid gap-4 sm:grid-cols-2">
        <div className="rounded-xl border border-white/[0.07] bg-black/20 p-4">
          <div className="mb-3 flex items-center gap-2 text-xs font-semibold text-zinc-200"><Clock3 size={14} className="text-violet-300" /> 3. Clip duration</div>
          <div className="flex flex-wrap gap-2">{durations.map((item) => <button type="button" key={item} onClick={() => { setDuration(item); setSaved(false); }} className={`choice-chip ${duration === item ? "choice-chip-active" : ""}`}>{item}</button>)}</div>
          {duration === "Custom" && <label className="mt-3 block text-[10px] text-zinc-500">Target duration in seconds<input type="number" min="10" max="600" value={customDuration} onChange={(event) => { setCustomDuration(event.target.value); setSaved(false); }} className="field mt-1 h-9 px-3 text-xs" /></label>}
        </div>
        <div className="rounded-xl border border-white/[0.07] bg-black/20 p-4">
          <div className="mb-3 flex items-center gap-2 text-xs font-semibold text-zinc-200"><MonitorPlay size={14} className="text-violet-300" /> 4. Aspect ratio</div>
          <div className="flex flex-wrap gap-2">{ratios.map((item) => <button type="button" key={item} onClick={() => { setAspectRatio(item); setSaved(false); }} className={`choice-chip ${aspectRatio === item ? "choice-chip-active" : ""}`}>{item}{item === "9:16" ? " · Shorts" : item === "1:1" ? " · Square" : " · Landscape"}</button>)}</div>
          <p className="mt-3 text-[10px] leading-4 text-zinc-600">The video will be reframed for the selected canvas. Face/speaker tracking will be applied when that processing feature is connected.</p>
        </div>
      </div>

      <div className="mt-5 flex flex-col justify-between gap-3 rounded-xl border border-violet-400/15 bg-violet-400/[0.045] p-4 sm:flex-row sm:items-center">
        <div className="min-w-0">
          <div className="mb-1 flex items-center gap-1.5 text-[10px] font-semibold uppercase tracking-wider text-violet-200"><Film size={12} /> Current generation preset</div>
          <p className="text-xs font-semibold text-white">{selectedClip.name} <span className="text-zinc-500">+</span> {selectedCaption.name}</p>
          <p className="mt-1 text-[10px] text-zinc-500">{config.duration} <span className="px-1">·</span> {aspectRatio} format</p>
        </div>
        <button type="button" onClick={saveConfiguration} className="secondary-button shrink-0">{saved ? <><Check size={14} /> Preferences saved</> : "Save preferences"} <ChevronDown size={13} className="rotate-[-90deg]" /></button>
      </div>
      <p className="mt-3 text-[10px] leading-4 text-zinc-600">Preferences are saved in this browser. AI transcription, clip detection, rendering and caption export are separate processing milestones and are not active yet.</p>
    </section>
  );
}
