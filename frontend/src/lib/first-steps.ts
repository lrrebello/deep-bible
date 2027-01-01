export type FirstStepStudy = {
  id: number;
  title: string;
  passage_label: string;
};

export type FirstStep = {
  step: number;
  title: string;
  reference: string;
  objective: string | null;
  introduction: string | null;
  practical_truth: string | null;
  weekly_practice: string | null;
  questions: string[];
  has_content: boolean;
  studies: FirstStepStudy[];
  completed: boolean;
};

export type FirstStepsTrail = {
  total_steps: number;
  steps_with_content: number;
  completed_count: number;
  next_step: number | null;
  logged_in: boolean;
  steps: FirstStep[];
};

/** Passo que a tela abre: o pedido na URL, senão o próximo não feito. */
export function initialStep(trail: FirstStepsTrail, requested: string | null): number {
  const parsed = Number(requested);
  if (Number.isInteger(parsed) && parsed >= 1 && parsed <= trail.total_steps) {
    return parsed;
  }
  return trail.next_step ?? 1;
}

export function trailProgressPercent(trail: FirstStepsTrail): number {
  if (!trail.total_steps) return 0;
  return Math.round((trail.completed_count / trail.total_steps) * 100);
}
