export interface CommentaryEntry {
  id: string;
  passage: string;
  author: string;
  work_title: string;
  tradition: string;
  content_type: "editorial_summary" | "direct_quote" | "paraphrase";
  content: string;
  source_reference: string;
  source_status: "verified" | "needs_verification" | "illustrative";
  interpretive_position: string;
  editorial_note?: string | null;
}
