import { create } from 'zustand'

const useReviewStore = create((set, get) => ({
  // Job state
  jobId: null,
  status: 'idle',   // idle | pending | running | complete | error
  progress: 0,
  currentStage: '',
  stageIndex: 0,
  totalStages: 12,
  log: '',

  // Data
  reviewCount: 0,
  summary: null,
  conciseSummary: null,      // string paragraph
  watchRecommendation: null, // { verdict, label, emoji, confidence, reason }
  movieName: null,           // Name of the selected dataset (if any)

  // Actions
  setJobId: (id) => set({ jobId: id }),

  setStatus: (s) => set({ status: s }),

  updateProgress: (data) => set({
    status: data.status,
    progress: data.progress,
    currentStage: data.stage,
    stageIndex: data.stage_index,
    totalStages: data.total_stages,
    log: data.log,
  }),

  setSummary: (data) => set({
    summary: data,
    conciseSummary: data?.concise_summary?.paragraph || null,
    watchRecommendation: data?.watch_recommendation || null,
    movieName: data?.movie_name || get().movieName,
  }),

  setReviewCount: (n) => set({ reviewCount: n }),

  setMovieName: (name) => set({ movieName: name }),

  reset: () => set({
    jobId: null,
    status: 'idle',
    progress: 0,
    currentStage: '',
    stageIndex: 0,
    log: '',
    reviewCount: 0,
    summary: null,
    conciseSummary: null,
    watchRecommendation: null,
    movieName: null,
  }),
}))

export default useReviewStore
