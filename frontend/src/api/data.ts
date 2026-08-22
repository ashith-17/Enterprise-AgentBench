import { request } from "./client";
import type { Agent, Conversation, Document, Message, Organization, Project } from "../types/api";

export const listOrganizations = () => request<Organization[]>("/organizations/me");

export const createOrganization = (payload: {
  name: string; slug: string; description?: string; website?: string;
}) => request<Organization>("/organizations", { method: "POST", body: JSON.stringify(payload) });

export const listProjects = () => request<Project[]>("/projects");

export const createProject = (payload: {
  organization_id: number; name: string; description?: string;
}) => request<Project>("/projects", { method: "POST", body: JSON.stringify(payload) });

export const listAgents = (projectId: number) =>
  request<Agent[]>(`/agents?project_id=${projectId}`);

export const createAgent = (payload: { project_id: number; name: string; description?: string }) =>
  request<Agent>("/agents", { method: "POST", body: JSON.stringify(payload) });

export const listConversations = (projectId: number) =>
  request<Conversation[]>(`/conversations?project_id=${projectId}`);

export const createConversation = (payload: { project_id: number; agent_id: number; title: string }) =>
  request<Conversation>("/conversations", { method: "POST", body: JSON.stringify(payload) });

export const deleteConversation = (id: number) =>
  request<void>(`/conversations/${id}`, { method: "DELETE" });

export const listMessages = (conversationId: number) =>
  request<Message[]>(`/messages?conversation_id=${conversationId}`);

export const listDocuments = (projectId: number) =>
  request<Document[]>(`/documents?project_id=${projectId}`);

export async function uploadDocument(projectId: number, file: File) {
  const form = new FormData();
  form.append("file", file);
  return request<Document>(`/documents/upload?project_id=${projectId}`, {
    method: "POST",
    body: form,
  });
}

export const deleteDocument = (id: number) =>
  request<void>(`/documents/${id}`, { method: "DELETE" });

export const downloadDocument = (id: number) =>
  `${import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000"}/documents/${id}/download`;
