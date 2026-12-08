export interface AccessStatus {
  has_access: boolean;
  access_type: "trial" | "membership" | "expired" | "admin";
  trial_active: boolean;
  trial_remaining_seconds: number;
  trial_expires_at: string | null;
  membership_active: boolean;
  membership_plan: string | null;
  membership_expires_at: string | null;
}

export interface UserProfile {
  state: string;
  board_id: number | null;
  board_name: string | null;
  board_slug: string | null;
  class_id: number | null;
  class_name: string | null;
  class_slug: string | null;
}

export interface User {
  id: number;
  name: string;
  email: string;
  mobile: string;
  role: "student" | "admin";
  profile: UserProfile | null;
  access: AccessStatus;
}

export interface BoardClass {
  id: number;
  name: string;
  slug: string;
  display_order: number;
}

export interface Board {
  id: number;
  name: string;
  slug: string;
  description: string;
  classes: BoardClass[];
}

export interface Subject {
  id: number;
  name: string;
  slug: string;
  section_category: string | null;
  description: string | null;
  chapter_count: number;
  test_count: number;
}

export interface Plan {
  code: string;
  name: string;
  amount_inr: number;
  amount_paise: number;
  days: number;
}
