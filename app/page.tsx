"use client";

import {
  Activity,
  ArrowDownToLine,
  ArrowRight,
  Bell,
  Clapperboard,
  Clock3,
  CloudUpload,
  Crown,
  Film,
  FolderOpen,
  HelpCircle,
  Home,
  Link2,
  Plus,
  Search,
  Settings2,
  Sparkles,
  WandSparkles,
  Zap,
} from "lucide-react";
import { useRef, useState } from "react";
import ClipStyleSelector from "@/components/clip-style-selector";

const projects = [
  {
    title: "The creator economy is changing",
    date: "Edited yesterday",
    clips: 6,
    duration: "48:32",
    tone: "from-violet-900/80 via-indigo-950 to-slate-950",
    label: "PODCAST",
  },
  {
    title: "How I built my first business",
    date: "Edited 2 days ago",
    clips: 4,
    duration: "32:14",
    tone: "from-amber-900/70 via-orange-950 to-slate-950",
    label: "INTERVIEW",
  },
  {
    title: "A better way to stay focused",
    date: "Edited 4 days ago",
    clips: 8,
    duration: "21:06",
    tone: "from-cyan-900/70 via-blue-950 to-slate-950",
    label: "TALK",
  },
];

export default function HomePage() {
  const [videoUrl, setVideoUrl] = useState("");
  const [notice, setNotice] = useState("");
  const [uploading, setUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const fileInput = useRef<HTMLInputElement>(null);

  function uploadVideo(file: File) {
    const allowedTypes = ["video/mp4", "video/quicktime", "video/mov", "video/webm"];
    if (!allowedTypes.includes(file.type)) {
      setNotice("Unsupported file type. Choose an MP4, MOV or WebM video.");
      return;
    }
    if (file.size > 2 * 1024 * 1024 * 1024) {
      setNotice("This video exceeds the 2 GB development upload limit.");
      return;
    }

    setUploading(true);
    setUploadProgress(0);
    setNotice(`Preparing ${file.name} for upload...`);
    const request = new XMLHttpRequest();
    request.open("POST", "http://127.0.0.1:8000/api/v1/videos/upload");
    request.upload.onprogress = (event) => {
      if (event.lengthComputable) {
        setUploadProgress(Math.round((event.loaded / event.total) * 100));
      }
    };
    request.onload = () => {
      setUploading(false);
      try {
        const result = JSON.parse(request.responseText);
        if (request.status === 201) {
          setUploadProgress(100);
          setNotice(`Upload complete: ${result.filename} (${(result.size_bytes / (1024 * 1024)).toFixed(1)} MB). Video is stored and ready for the next processing milestone.`);
        } else {
          setNotice(result.detail || `Upload failed (HTTP ${request.status}).`);
        }
      } catch {
        setNotice(`Upload failed (HTTP ${request.status}). Please try again.`);
      }
    };
    request.onerror = () => {
      setUploading(false);
      setNotice("Could not reach the ClipForge backend. Confirm the backend is running at http://127.0.0.1:8000.");
    };
    request.onabort = () => {
      setUploading(false);
      setNotice("Upload cancelled.");
    };
    const data = new FormData();
    data.append("file", file);
    request.send(data);
  }

  function handleUrlSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!videoUrl.trim()) {
      setNotice("Paste a video link to continue.");
      return;
    }
    setNotice("Video-link processing will be enabled in the next development milestone.");
  }

  function handleFileChange(event: React.ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    if (!file) return;
    uploadVideo(file);
    event.target.value = "";
  }

  return (
    <div className="app-shell flex min-h-screen">
      <aside className="sidebar fixed inset-y-0 left-0 z-20 flex flex-col px-4 py-6">
        <a href="/" className="mb-10 flex items-center gap-3 px-1">
          <span className="brand-mark"><Clapperboard size={19} strokeWidth={2.2} /></span>
          <span className="brand-name text-[17px] font-bold tracking-tight">ClipForge<span className="text-violet-400"> AI</span></span>
        </a>

        <div className="sidebar-label mb-3 px-3 text-[10px] font-semibold uppercase tracking-[0.18em] text-zinc-600">Workspace</div>
        <nav className="space-y-1">
          <a className="nav-link active" href="#"><Home size={17} /><span className="sidebar-label">Overview</span></a>
          <a className="nav-link" href="#projects"><FolderOpen size={17} /><span className="sidebar-label">My projects</span></a>
          <a className="nav-link" href="#create"><WandSparkles size={17} /><span className="sidebar-label">AI clip maker</span></a>
        </nav>

        <div className="sidebar-label mb-3 mt-9 px-3 text-[10px] font-semibold uppercase tracking-[0.18em] text-zinc-600">Manage</div>
        <nav className="space-y-1">
          <a className="nav-link" href="#exports"><ArrowDownToLine size={17} /><span className="sidebar-label">Exports</span></a>
          <a className="nav-link" href="#settings"><Settings2 size={17} /><span className="sidebar-label">Settings</span></a>
        </nav>

        <div className="mt-auto sidebar-footer rounded-xl border border-white/[0.07] bg-white/[0.025] p-3">
          <div className="mb-2 flex items-center gap-2 text-xs font-semibold text-zinc-200"><Crown size={14} className="text-amber-300" /> Free plan</div>
          <div className="mb-2 h-1.5 overflow-hidden rounded-full bg-white/10"><div className="h-full w-[18%] rounded-full bg-violet-500" /></div>
          <p className="text-[10px] leading-4 text-zinc-500">Your workspace is ready to create.</p>
          <button className="mt-3 w-full rounded-lg border border-violet-400/20 bg-violet-500/10 px-2 py-2 text-[11px] font-semibold text-violet-200">Explore plans <ArrowRight size={12} className="ml-1 inline" /></button>
        </div>
        <div className="mt-5 flex items-center gap-2 px-2 text-[11px] text-zinc-600"><HelpCircle size={14} /><span className="sidebar-label">Help centre</span></div>
      </aside>

      <main className="ml-0 min-w-0 flex-1 md:ml-[76px] lg:ml-[248px]">
        <header className="sticky top-0 z-10 flex h-[72px] items-center justify-between border-b border-white/[0.07] bg-[#09090f]/85 px-5 backdrop-blur-xl sm:px-8">
          <div>
            <div className="text-xs text-zinc-500">Workspace / <span className="text-zinc-300">Overview</span></div>
          </div>
          <div className="flex items-center gap-3">
            <button aria-label="Search" className="rounded-lg p-2 text-zinc-400 hover:bg-white/5 hover:text-white"><Search size={17} /></button>
            <button aria-label="Notifications" className="rounded-lg p-2 text-zinc-400 hover:bg-white/5 hover:text-white"><Bell size={17} /></button>
            <div className="ml-1 grid h-8 w-8 place-items-center rounded-full border border-violet-300/20 bg-violet-500/20 text-xs font-bold text-violet-200">WI</div>
          </div>
        </header>

        <div className="mx-auto max-w-[1320px] px-5 py-8 sm:px-8 sm:py-10">
          <section className="mb-8 flex flex-col justify-between gap-4 sm:flex-row sm:items-end">
            <div>
              <div className="mb-2 flex items-center gap-2 text-xs font-medium text-violet-300"><Sparkles size={14} /> YOUR CREATIVE WORKSPACE</div>
              <h1 className="text-2xl font-semibold tracking-tight text-white sm:text-[30px]">Make every moment count.</h1>
              <p className="mt-2 text-sm text-zinc-500">Turn your long videos into short-form content people want to watch.</p>
            </div>
            <button onClick={() => document.getElementById("create")?.scrollIntoView({ behavior: "smooth" })} className="primary-button self-start sm:self-auto"><Plus size={16} /> Create new clips</button>
          </section>

          <section id="create" className="upload-card mb-9 rounded-2xl p-5 sm:p-7">
            <div className="mb-5 flex items-center gap-2">
              <span className="grid h-9 w-9 place-items-center rounded-xl bg-violet-400/15 text-violet-300"><WandSparkles size={18} /></span>
              <div>
                <h2 className="text-sm font-semibold text-white">Start with a video</h2>
                <p className="mt-0.5 text-xs text-zinc-500">Upload a file or add a video link to get started.</p>
              </div>
            </div>

            <div className="grid gap-4 lg:grid-cols-[1.05fr_0.95fr]">
              <button disabled={uploading} onClick={() => fileInput.current?.click()} className="drop-zone flex min-h-[190px] flex-col items-center justify-center rounded-xl px-5 py-7 text-center disabled:cursor-wait disabled:opacity-70">
                <span className="mb-3 grid h-12 w-12 place-items-center rounded-2xl bg-violet-400/15 text-violet-300"><CloudUpload size={23} /></span>
                <span className="text-sm font-semibold text-zinc-100">{uploading ? "Uploading your video..." : "Upload your video"}</span>
                <span className="mt-1.5 text-xs text-zinc-500">MP4, MOV or WEBM · Maximum 2 GB</span>
                {uploading && <div className="mt-4 w-full max-w-xs"><div className="mb-1 flex justify-between text-[10px] text-violet-200"><span>Uploading</span><span>{uploadProgress}%</span></div><div className="h-1.5 overflow-hidden rounded-full bg-white/10"><div className="h-full rounded-full bg-violet-400 transition-all" style={{ width: `${uploadProgress}%` }} /></div></div>}
                <span className="mt-4 rounded-lg border border-white/10 bg-white/[0.04] px-3 py-2 text-[11px] font-semibold text-zinc-300">{uploading ? "Please wait..." : "Choose a file"}</span>
                <input ref={fileInput} type="file" accept="video/mp4,video/quicktime,video/webm" className="hidden" onChange={handleFileChange} disabled={uploading} />
              </button>

              <div className="flex flex-col justify-center rounded-xl border border-white/[0.06] bg-black/20 p-5 sm:p-6">
                <div className="mb-3 flex items-center gap-2 text-xs font-semibold text-zinc-300"><Link2 size={15} className="text-violet-300" /> Import from a link</div>
                <form onSubmit={handleUrlSubmit} className="space-y-3">
                  <input className="field h-11 px-3 text-xs" type="url" value={videoUrl} onChange={(e) => setVideoUrl(e.target.value)} placeholder="Paste a YouTube video URL..." aria-label="Video URL" />
                  <button type="submit" className="primary-button w-full">Continue <ArrowRight size={15} /></button>
                </form>
                <div className="mt-4 flex items-center gap-2 text-[10px] text-zinc-600"><Zap size={12} className="text-violet-400" /> AI moment detection and clip generation are on the roadmap.</div>
              </div>
            </div>
            {notice && <p role="status" className="mt-4 rounded-lg border border-violet-400/15 bg-violet-400/[0.07] px-3 py-2 text-xs text-violet-200">{notice}</p>}
          </section>

          <ClipStyleSelector />

          <section className="mb-8 grid gap-3 sm:grid-cols-3">
            <div className="rounded-xl border border-white/[0.07] bg-white/[0.025] p-4">
              <div className="mb-3 flex items-center justify-between text-xs text-zinc-500"><span>Projects created</span><Film size={15} /></div>
              <div className="text-2xl font-semibold text-white">0</div>
              <div className="mt-1 text-[11px] text-zinc-600">Your projects will appear here</div>
            </div>
            <div className="rounded-xl border border-white/[0.07] bg-white/[0.025] p-4">
              <div className="mb-3 flex items-center justify-between text-xs text-zinc-500"><span>Clips generated</span><Clapperboard size={15} /></div>
              <div className="text-2xl font-semibold text-white">0</div>
              <div className="mt-1 text-[11px] text-zinc-600">Ready when you are</div>
            </div>
            <div className="rounded-xl border border-white/[0.07] bg-white/[0.025] p-4">
              <div className="mb-3 flex items-center justify-between text-xs text-zinc-500"><span>Time saved</span><Clock3 size={15} /></div>
              <div className="text-2xl font-semibold text-white">—</div>
              <div className="mt-1 text-[11px] text-zinc-600">Tracked as you create</div>
            </div>
          </section>

          <section id="projects">
            <div className="mb-4 flex items-center justify-between">
              <div><h2 className="text-base font-semibold text-white">Recent projects</h2><p className="mt-1 text-xs text-zinc-500">Your latest video work in one place.</p></div>
              <button className="text-xs font-medium text-violet-300 hover:text-violet-200">View all <ArrowRight size={13} className="ml-1 inline" /></button>
            </div>
            <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
              {projects.map((project) => (
                <article key={project.title} className="project-card overflow-hidden rounded-xl">
                  <div className={`thumb flex h-36 items-end justify-between bg-gradient-to-br p-4 ${project.tone}`}>
                    <span className="relative z-[1] rounded-md border border-white/10 bg-black/30 px-2 py-1 text-[9px] font-semibold tracking-wider text-white/80">{project.label}</span>
                    <span className="relative z-[1] rounded-md bg-black/50 px-2 py-1 text-[10px] text-white/80">{project.duration}</span>
                  </div>
                  <div className="p-4">
                    <h3 className="truncate text-sm font-semibold text-zinc-200">{project.title}</h3>
                    <div className="mt-2 flex items-center justify-between text-[11px] text-zinc-500"><span>{project.date}</span><span>{project.clips} clips</span></div>
                  </div>
                </article>
              ))}
            </div>
            <p className="mt-4 text-center text-[10px] text-zinc-700">Preview content only. Real projects will appear after video processing is connected.</p>
          </section>

          <footer className="mt-12 border-t border-white/[0.06] pt-5 text-center text-[10px] text-zinc-700">ClipForge AI · Built to turn long videos into standout moments.</footer>
        </div>
      </main>
    </div>
  );
}
