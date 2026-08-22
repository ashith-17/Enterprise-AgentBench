import { request } from "./client";
import type { ChatResponse } from "../types/api";

export async function sendChat(payload: {
  conversation_id: number;
  message: string;
  use_rag: boolean;
  rag_top_k: number;
  rag_rerank_top_k: number;
}) {
  return request<ChatResponse>("/ai/chat", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}
