export interface Run {
  run: string;
  arm: "control" | "treatment";
  n: number;
  modules: number;
  seed: number;
  completed: boolean;
  stalled: boolean;
  time_steps: number;
  total_actuations: number;
  avg_parallel_actuations: number;
  avg_surface_modules: number;
  candidates: number;
  refused_lock: number;
  refused_depth: number;
  depth_refusals_globally_safe: number;
  connected_at_end: boolean;
  in_goal_at_end: number;
}

export interface Case { seed: number; control: Run; treatment: Run; step_difference: number }

export interface Side {
  side: number;
  role: string;
  verdict: string;
  summary: { n: number; mean: number; sd: number; lo: number; hi: number; half_width: number; precision_floor: number; discordant_pairs: number; discordant_floor: number };
  parallel_gain: { mean: number; lo: number; hi: number };
  cases: Case[];
}
