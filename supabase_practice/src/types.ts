export interface Profile {
  id: number;
  name: string;
  status: string;
  created_at: string;
}

export interface Agent {
  id: number;
  title: string;
  description: string;
  content: string;
  agent_type: string;
  author_id: number;
  created_at: string;
  likes_count: number;
  copy_count: number;
  profiles?: Profile;
  tags?: Tag[];
}

export interface Tag {
  id: number;
  name: string;
}

export interface AgentTag {
  agent_id: number;
  tag_id: number;
}

export interface Like {
  user_id: number;
  agent_id: number;
}
