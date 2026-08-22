export type User = {
  id: number;
  email: string;
  full_name: string;
  phone_number: string | null;
  role: string;
  is_active: boolean;
  is_verified: boolean;
};

export type TokenResponse = {
  access_token: string;
  token_type: string;
};

export type Organization = {
  id: number;
  name: string;
  slug: string;
  description: string | null;
  website: string | null;
  is_active: boolean;
};

export type Project = {
  id: number;
  organization_id: number;
  name: string;
  description: string | null;
  status: string;
  is_active: boolean;
};

export type Agent = {
  id: number;
  project_id: number;
  name: string;
  description: string | null;
  is_active: boolean;
};

export type Conversation = {
  id: number;
  project_id: number;
  agent_id: number;
  title: string;
  status: string;
  created_by: number;
  is_active: boolean;
};

export type Message = {
  id: number;
  conversation_id: number;
  role: string;
  content: string;
  model_name: string | null;
  prompt_tokens: number;
  completion_tokens: number;
  total_tokens: number;
  latency: number | null;
  is_active: boolean;
};

export type Source = Record<string, unknown>;

export type ChatResponse = {
  content: string;
  model: string;
  prompt_tokens: number;
  completion_tokens: number;
  total_tokens: number;
  latency: number;
  sources?: Source[];
};

export type Document = {
  id: number;
  project_id: number;
  uploaded_by: number;
  filename: string;
  file_type: string;
  file_size: number;
  storage_path: string;
  status: string;
  created_at: string;
  is_active: boolean;
};
