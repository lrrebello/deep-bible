export type ReadingPlanStudy = {
  id: number;
  title: string;
  passage_label: string;
  audience_age_group: string;
};

export type ReadingPlanDay = {
  day: number;
  book_order: number;
  book_name: string;
  book_abbreviation: string;
  testament: string;
  chapter_start: number;
  chapter_end: number;
  chapter_count: number;
  reference: string;
  title: string | null;
  summary: string | null;
  introduction: string | null;
  reflection: string | null;
  practical_truths: string[];
  has_content: boolean;
  studies: ReadingPlanStudy[];
  completed: boolean;
};

export type ReadingPlan = {
  total_days: number;
  days_with_content: number;
  completed_count: number;
  next_day: number | null;
  logged_in: boolean;
  audience_age_group?: string | null;
  days: ReadingPlanDay[];
};

export type ReadingPlanBookGroup = {
  book_order: number;
  book_name: string;
  testament: string;
  days: ReadingPlanDay[];
  completed_count: number;
};

/** Agrupa os dias por livro, na ordem do plano, para o calendário. */
export function groupDaysByBook(days: ReadingPlanDay[]): ReadingPlanBookGroup[] {
  const groups: ReadingPlanBookGroup[] = [];
  for (const day of days) {
    const last = groups[groups.length - 1];
    if (!last || last.book_order !== day.book_order) {
      groups.push({
        book_order: day.book_order,
        book_name: day.book_name,
        testament: day.testament,
        days: [day],
        completed_count: day.completed ? 1 : 0,
      });
    } else {
      last.days.push(day);
      if (day.completed) last.completed_count += 1;
    }
  }
  return groups;
}

/** Dia que a tela abre: o pedido na URL, senão o próximo não lido. */
export function initialDay(plan: ReadingPlan, requested: string | null): number {
  const parsed = Number(requested);
  if (Number.isInteger(parsed) && parsed >= 1 && parsed <= plan.total_days) {
    return parsed;
  }
  return plan.next_day ?? 1;
}

export function progressPercent(plan: ReadingPlan): number {
  if (!plan.total_days) return 0;
  return Math.round((plan.completed_count / plan.total_days) * 100);
}

const AUDIENCE_LABELS: Record<string, string> = {
  adult: "Adultos",
  youth: "Jovens",
  child: "Crianças",
};

export function audienceLabel(audience: string): string {
  return AUDIENCE_LABELS[audience] ?? "Adultos";
}
