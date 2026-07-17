import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import * as studyPackService from "@/services/studyPackService";
import * as chatService from "@/services/chatService";

export function useSubjects() {
  return useQuery({ queryKey: ["subjects"], queryFn: studyPackService.getSubjects });
}

export function useStudyPacks() {
  return useQuery({ queryKey: ["study-packs"], queryFn: studyPackService.getStudyPacks });
}

export function useStudyPack(id: string | undefined) {
  return useQuery({
    queryKey: ["study-pack", id],
    queryFn: () => studyPackService.getStudyPackById(id as string),
    enabled: Boolean(id),
  });
}

export function useToggleFavorite() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: studyPackService.toggleFavorite,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["study-packs"] });
    },
  });
}

export function useChatSessions() {
  return useQuery({ queryKey: ["chat-sessions"], queryFn: chatService.getChatSessions });
}

export function useChatSession(id: string | undefined) {
  return useQuery({
    queryKey: ["chat-session", id],
    queryFn: () => chatService.getChatSessionById(id as string),
    enabled: Boolean(id),
  });
}

export function useApiStatus() {
  return useQuery({ queryKey: ["api-status"], queryFn: chatService.getApiStatus, refetchInterval: 30000 });
}
