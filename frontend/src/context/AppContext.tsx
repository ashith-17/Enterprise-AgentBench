import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import * as authApi from "../api/auth";
import * as dataApi from "../api/data";
import { apiBaseUrl, getToken } from "../api/client";
import type { Agent, Conversation, Organization, Project, User } from "../types/api";

type AppContextValue = {
  user: User | null;
  organizations: Organization[];
  projects: Project[];
  agents: Agent[];
  conversations: Conversation[];
  currentOrganization: Organization | null;
  currentProject: Project | null;
  currentAgent: Agent | null;
  currentConversation: Conversation | null;
  loading: boolean;
  connected: boolean;
  setCurrentOrganization: (org: Organization | null) => void;
  setCurrentProject: (project: Project | null) => void;
  setCurrentAgent: (agent: Agent | null) => void;
  setCurrentConversation: (conversation: Conversation | null) => void;
  refreshAll: () => Promise<void>;
  createConversation: (title: string) => Promise<Conversation | null>;
  createAgent: (name?: string) => Promise<Agent | null>;
  signOut: () => void;
};

const Context = createContext<AppContextValue | null>(null);

export function AppProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [organizations, setOrganizations] = useState<Organization[]>([]);
  const [projects, setProjects] = useState<Project[]>([]);
  const [agents, setAgents] = useState<Agent[]>([]);
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [currentOrganization, setCurrentOrganizationState] = useState<Organization | null>(null);
  const [currentProject, setCurrentProjectState] = useState<Project | null>(null);
  const [currentAgent, setCurrentAgentState] = useState<Agent | null>(null);
  const [currentConversation, setCurrentConversationState] = useState<Conversation | null>(null);
  const [loading, setLoading] = useState(true);
  const [connected, setConnected] = useState(false);

  const loadScoped = useCallback(async (project: Project | null) => {
    if (!project) {
      setAgents([]);
      setConversations([]);
      return;
    }
    const [a, c] = await Promise.all([
      dataApi.listAgents(project.id),
      dataApi.listConversations(project.id),
    ]);
    setAgents(a);
    setConversations(c);
    setCurrentAgentState((prev) => a.find((x) => x.id === prev?.id) ?? a[0] ?? null);
    setCurrentConversationState((prev) => c.find((x) => x.id === prev?.id) ?? c[0] ?? null);
  }, []);

  const refreshAll = useCallback(async () => {
    setLoading(true);
    try {
      setConnected(true);
      const currentUser = await authApi.me();
      setUser(currentUser);
      const [orgs, ps] = await Promise.all([
        dataApi.listOrganizations(),
        dataApi.listProjects(),
      ]);
      setOrganizations(orgs);
      setProjects(ps);
      const savedOrg = Number(localStorage.getItem("eab_org_id") || 0);
      const savedProject = Number(localStorage.getItem("eab_project_id") || 0);
      const org = orgs.find((x) => x.id === savedOrg) ?? orgs[0] ?? null;
      const project = ps.find((x) => x.id === savedProject) ?? ps.find((x) => x.organization_id === org?.id) ?? ps[0] ?? null;
      setCurrentOrganizationState(org);
      setCurrentProjectState(project);
      await loadScoped(project);
    } catch (e: any) {
      setConnected(false);
      if (e?.status === 401) {
        authApi.logout();
        setUser(null);
      }
    } finally {
      setLoading(false);
    }
  }, [loadScoped]);

  useEffect(() => {
    if (getToken()) void refreshAll();
    else {
      setLoading(false);
      setConnected(true);
    }
  }, [refreshAll]);

  const setCurrentOrganization = (org: Organization | null) => {
    localStorage.setItem("eab_org_id", org ? String(org.id) : "");
    setCurrentOrganizationState(org);
    if (org) {
      const project = projects.find((p) => p.organization_id === org.id) ?? null;
      setCurrentProject(project);
    }
  };

  const setCurrentProject = (project: Project | null) => {
    localStorage.setItem("eab_project_id", project ? String(project.id) : "");
    setCurrentProjectState(project);
    setCurrentAgentState(null);
    setCurrentConversationState(null);
    void loadScoped(project).catch(() => {});
  };

  const setCurrentAgent = (agent: Agent | null) => {
    setCurrentAgentState(agent);
    setCurrentConversationState((prev) => conversations.find((c) => c.id === prev?.id && c.agent_id === agent?.id) ?? null);
  };

  const createAgent = async (name = "Enterprise Assistant") => {
    if (!currentProject) return null;
    const agent = await dataApi.createAgent({
      project_id: currentProject.id,
      name,
      description: "Enterprise knowledge assistant",
    });
    setAgents((prev) => [agent, ...prev]);
    setCurrentAgentState(agent);
    return agent;
  };

  const createConversation = async (title: string) => {
    if (!currentProject || !currentAgent) return null;
    const c = await dataApi.createConversation({
      project_id: currentProject.id,
      agent_id: currentAgent.id,
      title,
    });
    setConversations((prev) => [c, ...prev]);
    setCurrentConversationState(c);
    return c;
  };

  const signOut = () => {
    authApi.logout();
    setUser(null);
    setOrganizations([]);
    setProjects([]);
    setAgents([]);
    setConversations([]);
    setCurrentOrganizationState(null);
    setCurrentProjectState(null);
    setCurrentAgentState(null);
    setCurrentConversationState(null);
  };

  const value = useMemo(() => ({
    user, organizations, projects, agents, conversations, currentOrganization, currentProject,
    currentAgent, currentConversation, loading, connected,
    setCurrentOrganization, setCurrentProject, setCurrentAgent, setCurrentConversation: setCurrentConversationState,
    refreshAll, createConversation, createAgent, signOut,
  }), [user, organizations, projects, agents, conversations, currentOrganization, currentProject,
       currentAgent, currentConversation, loading, connected, refreshAll, loadScoped]);

  return <Context.Provider value={value}>{children}</Context.Provider>;
}

export function useApp() {
  const value = useContext(Context);
  if (!value) throw new Error("useApp must be used inside AppProvider");
  return value;
}
