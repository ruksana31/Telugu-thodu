export interface Source {
  lesson_name: string;
  chapter_id: string;
}

export interface CheckQuestion {
  question: string;
  options: string[];
  correct_index: number;
}

export interface ExplainResponse {
  
  explanation: string;
  sources: Source[];
  from_textbook:boolean;
  check_question: CheckQuestion;
}

export interface Message {
  id: number;
  role: "student" | "bot";
  text?: string;
  response?: ExplainResponse;
}
export interface VocabItem {
  word: string;
  meaning: string;
}

export interface SummaryResponse {
  summary: string;
  key_points: string[];
  vocabulary_list: VocabItem[];
}