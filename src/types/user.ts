export type UserRole = 'student' | 'teacher' | 'admin' | 'parent' | 'guest';

export type SubscriptionStatus =
  | 'active'
  | 'trialing'
  | 'past_due'
  | 'canceled'
  | 'incomplete'
  | 'free';

export interface SubscriptionState {
  status: SubscriptionStatus | string;
  plan: string;
  is_trial?: boolean;
  start_date?: string;
  trial_end_date?: string;
  end_date?: string;
  cancel_at_period_end?: boolean;
  created_at?: string;
  updated_at?: string;
}

export interface UserProfile {
  email: string;
  name: string;
  role: UserRole;
  accessRole?: UserRole;
  username?: string;
  avatar?: string;
  mbti?: string;
  age?: number | string;
  interests?: string[];
  identityScore?: number;
  identityType?: string;
  isPremium?: boolean;
  subscription?: SubscriptionState;
}
