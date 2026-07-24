import type { ChatSession } from "@/types";

export const chatSessions: ChatSession[] = [
  {
    id: "chat-1",
    title: "Explain SN2 backside attack",
    studyPackId: "pack-2",
    updatedAt: "2026-07-13T16:02:00Z",
    messages: [
      { id: "m-1", role: "user", content: "Why does SN2 cause inversion of configuration?", createdAt: "2026-07-13T16:00:00Z" },
      {
        id: "m-2",
        role: "assistant",
        content:
          "Because the nucleophile attacks from the side directly opposite the leaving group. As it pushes in, the other three substituents flip through the carbon like an umbrella caught in the wind — that flip is the inversion.",
        createdAt: "2026-07-13T16:00:20Z",
      },
      { id: "m-3", role: "user", content: "Does that happen every time, even with a weak nucleophile?", createdAt: "2026-07-13T16:01:40Z" },
      {
        id: "m-4",
        role: "assistant",
        content:
          "Only if the reaction actually goes through SN2. With a weak nucleophile and a hindered substrate, the reaction may shift toward SN1 instead, which racemizes rather than inverts.",
        createdAt: "2026-07-13T16:02:00Z",
      },
    ],
  },
  {
    id: "chat-2",
    title: "BST deletion, two-child case",
    studyPackId: "pack-1",
    updatedAt: "2026-07-11T10:30:00Z",
    messages: [
      { id: "m-5", role: "user", content: "Walk me through deleting a node with two children.", createdAt: "2026-07-11T10:28:00Z" },
      {
        id: "m-6",
        role: "assistant",
        content:
          "Find the in-order successor — the smallest value in the right subtree. Copy that value into the node you're deleting, then recursively delete the successor from the right subtree (it has at most one child, so that step is easy).",
        createdAt: "2026-07-11T10:29:10Z",
      },
    ],
  },
  {
    id: "chat-3",
    title: "Quick diagonalization check",
    studyPackId: "pack-3",
    updatedAt: "2026-07-09T19:12:00Z",
    messages: [
      { id: "m-7", role: "user", content: "Is every matrix diagonalizable?", createdAt: "2026-07-09T19:11:00Z" },
      {
        id: "m-8",
        role: "assistant",
        content:
          "No — only if it has n linearly independent eigenvectors. A matrix with a repeated eigenvalue but too few independent eigenvectors (a 'defective' matrix) can't be diagonalized.",
        createdAt: "2026-07-09T19:12:00Z",
      },
    ],
  },
];

export const suggestedPrompts = [
  "Summarize this topic in 3 bullet points",
  "Quiz me on this study pack",
  "Explain like I'm a beginner",
  "Give me a real-world example",
  "What should I review before the exam?",
];
