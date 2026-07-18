import type { StudyPack, Subject } from "@/types";

export const subjects: Subject[] = [
  { id: "sub-1", name: "Organic Chemistry", emoji: "🧪", color: "teal", packCount: 6, progress: 62 },
  { id: "sub-2", name: "Data Structures", emoji: "🧩", color: "ink", progress: 78, packCount: 9 },
  { id: "sub-3", name: "World History", emoji: "🏛️", color: "amber", packCount: 4, progress: 35 },
  { id: "sub-4", name: "Linear Algebra", emoji: "📐", color: "coral", packCount: 5, progress: 51 },
  { id: "sub-5", name: "Spanish II", emoji: "🗣️", color: "teal", packCount: 3, progress: 20 },
  { id: "sub-6", name: "Microeconomics", emoji: "📈", color: "ink", packCount: 5, progress: 44 },
];

export const studyPacks: StudyPack[] = [
  {
    id: "pack-1",
    subjectId: "sub-2",
    title: "Binary Search Trees",
    topics: ["BST insertion", "Traversals", "Balancing", "Time complexity"],
    favorite: true,
    updatedAt: "2026-07-12T09:20:00Z",
    progress: 80,
    notes:
      "A binary search tree keeps every left child smaller than its parent and every right child larger. That ordering is what makes lookups fast: at each node you throw away half the remaining tree.\n\nInsertion walks down from the root comparing values, and inserts at the first empty spot. Deletion is trickier — the three cases (leaf, one child, two children) each need different handling. For two children, replace the node with its in-order successor.\n\nAn unbalanced BST degrades to a linked list (O(n) lookups). Self-balancing variants like AVL and Red-Black trees fix this by rotating nodes to keep height roughly log(n).",
    cheatSheet: [
      {
        id: "cs-1",
        heading: "Traversal Types",
        kind: "table",
        table: {
          headers: ["Traversal", "Order", "Use case"],
          rows: [
            ["In-order", "Left → Node → Right", "Sorted output"],
            ["Pre-order", "Node → Left → Right", "Copy the tree"],
            ["Post-order", "Left → Right → Node", "Delete the tree"],
          ],
        },
      },
      {
        id: "cs-2",
        heading: "Key Properties",
        kind: "bullets",
        bullets: [
          "Left subtree values < node value < right subtree values",
          "Average lookup, insert, delete: O(log n)",
          "Worst case (unbalanced): O(n)",
          "In-order traversal of a BST yields sorted order",
        ],
      },
      {
        id: "cs-3",
        heading: "Insert (TypeScript)",
        kind: "code",
        code: {
          language: "typescript",
          snippet:
            "function insert(node: Node | null, value: number): Node {\n  if (!node) return { value, left: null, right: null };\n  if (value < node.value) node.left = insert(node.left, value);\n  else node.right = insert(node.right, value);\n  return node;\n}",
        },
      },
      {
        id: "cs-4",
        heading: "Complexity",
        kind: "formula",
        formula: [
          { label: "Balanced height", expression: "h = O(log n)" },
          { label: "Search / Insert / Delete", expression: "O(h)", note: "O(log n) balanced, O(n) worst case" },
        ],
      },
    ],
    flashcards: [
      { id: "fc-1", front: "What property defines a BST?", back: "Left < Node < Right, for every subtree.", learned: true, favorite: false },
      { id: "fc-2", front: "In-order traversal of a BST returns values in what order?", back: "Sorted ascending order.", learned: true, favorite: true },
      { id: "fc-3", front: "What is the worst-case search time in an unbalanced BST?", back: "O(n), when the tree degenerates into a linked list.", learned: false, favorite: false },
      { id: "fc-4", front: "How do you delete a node with two children?", back: "Replace it with its in-order successor (smallest value in right subtree), then delete that successor.", learned: false, favorite: true },
      { id: "fc-5", front: "Name two self-balancing BST variants.", back: "AVL trees and Red-Black trees.", learned: false, favorite: false },
    ],
    resources: [
      { id: "r-1", title: "Visualizing BST operations", type: "video", url: "#" },
      { id: "r-2", title: "MIT OCW: Binary Search Trees", type: "pdf", url: "#" },
      { id: "r-3", title: "VisuAlgo — interactive BST", type: "site", url: "#" },
    ],
  },
  {
    id: "pack-2",
    subjectId: "sub-1",
    title: "SN1 vs SN2 Reactions",
    topics: ["Nucleophilic substitution", "Reaction rate", "Stereochemistry"],
    favorite: false,
    updatedAt: "2026-07-10T14:05:00Z",
    progress: 55,
    notes:
      "SN1 and SN2 are the two core mechanisms for nucleophilic substitution, and the exam is really testing whether you can tell them apart from the substrate and conditions.\n\nSN2 is a single concerted step: the nucleophile attacks the backside of the carbon as the leaving group departs, producing inversion of configuration (like an umbrella flipping inside out). It prefers primary carbons and strong nucleophiles.\n\nSN1 happens in two steps: the leaving group leaves first, forming a carbocation, then the nucleophile attacks from either face. This gives a racemic mixture and favors tertiary carbons, since more substituted carbocations are more stable.",
    cheatSheet: [
      {
        id: "cs-5",
        heading: "SN1 vs SN2 at a glance",
        kind: "table",
        table: {
          headers: ["Feature", "SN1", "SN2"],
          rows: [
            ["Steps", "2 (carbocation intermediate)", "1 (concerted)"],
            ["Rate law", "rate = k[substrate]", "rate = k[substrate][nucleophile]"],
            ["Best substrate", "Tertiary", "Primary"],
            ["Stereochemistry", "Racemization", "Inversion"],
          ],
        },
      },
      {
        id: "cs-6",
        heading: "Quick Tells",
        kind: "bullets",
        bullets: [
          "Bulky nucleophile + hindered carbon → SN1 favored",
          "Polar protic solvent stabilizes carbocations → favors SN1",
          "Polar aprotic solvent boosts nucleophile strength → favors SN2",
          "Strong, small nucleophile (e.g. OH⁻, CN⁻) → SN2",
        ],
      },
    ],
    flashcards: [
      { id: "fc-6", front: "Which mechanism proceeds through a carbocation intermediate?", back: "SN1.", learned: true, favorite: false },
      { id: "fc-7", front: "Which mechanism causes inversion of configuration?", back: "SN2 — the nucleophile attacks from the opposite side of the leaving group.", learned: false, favorite: false },
      { id: "fc-8", front: "Which substrate type favors SN1?", back: "Tertiary carbons, because the resulting carbocation is more stable.", learned: false, favorite: false },
    ],
    resources: [
      { id: "r-4", title: "Reaction mechanism animations", type: "video", url: "#" },
      { id: "r-5", title: "Practice problem set", type: "pdf", url: "#" },
    ],
  },
  {
    id: "pack-3",
    subjectId: "sub-4",
    title: "Eigenvalues & Eigenvectors",
    topics: ["Characteristic polynomial", "Diagonalization", "Applications"],
    favorite: true,
    updatedAt: "2026-07-08T11:40:00Z",
    progress: 40,
    notes:
      "An eigenvector of a matrix A is a nonzero vector v that only gets scaled (not rotated) when A is applied to it: Av = λv. The scalar λ is the eigenvalue.\n\nTo find eigenvalues, solve det(A − λI) = 0, the characteristic polynomial. Once you have λ, plug back in and solve (A − λI)v = 0 for the eigenvector.\n\nDiagonalization rewrites A as PDP⁻¹, where D is diagonal with the eigenvalues and P's columns are the corresponding eigenvectors. This only works if A has enough independent eigenvectors.",
    cheatSheet: [
      {
        id: "cs-7",
        heading: "Core Formulas",
        kind: "formula",
        formula: [
          { label: "Eigenvalue equation", expression: "Av = λv" },
          { label: "Characteristic polynomial", expression: "det(A − λI) = 0" },
          { label: "Diagonalization", expression: "A = PDP⁻¹", note: "requires n independent eigenvectors" },
        ],
      },
      {
        id: "cs-8",
        heading: "Steps to solve",
        kind: "bullets",
        bullets: [
          "1. Compute det(A − λI) and set it to zero",
          "2. Solve the polynomial for λ (the eigenvalues)",
          "3. For each λ, solve (A − λI)v = 0 for v",
          "4. Normalize v if an orthonormal basis is needed",
        ],
      },
    ],
    flashcards: [
      { id: "fc-9", front: "What equation defines an eigenvector?", back: "Av = λv, for nonzero v.", learned: true, favorite: true },
      { id: "fc-10", front: "How do you find eigenvalues?", back: "Solve det(A − λI) = 0.", learned: false, favorite: false },
    ],
    resources: [{ id: "r-6", title: "3Blue1Brown: Eigenvectors visually", type: "video", url: "#" }],
  },
  {
    id: "pack-4",
    subjectId: "sub-3",
    title: "The Fall of the Roman Republic",
    topics: ["Gracchi reforms", "Marius & Sulla", "Caesar's rise"],
    favorite: false,
    updatedAt: "2026-07-05T08:15:00Z",
    progress: 25,
    notes:
      "The Republic's collapse wasn't a single event but a century-long erosion of norms, starting with the Gracchi brothers' land reforms in 133 BCE, which broke the taboo against political violence when Tiberius Gracchus was killed by senators.\n\nMarius's military reforms professionalized the army and tied soldiers' loyalty to their generals rather than the state — a shift that made civil war structurally more likely. Sulla later marched on Rome itself, setting a precedent Caesar would follow decades later.\n\nCaesar's crossing of the Rubicon in 49 BCE was the final break, triggering civil war and ultimately the Republic's transformation into the Empire under Augustus.",
    cheatSheet: [
      {
        id: "cs-9",
        heading: "Timeline",
        kind: "table",
        table: {
          headers: ["Year (BCE)", "Event"],
          rows: [
            ["133", "Tiberius Gracchus's land reform & assassination"],
            ["107", "Marius opens army recruitment to the poor"],
            ["82", "Sulla marches on Rome, becomes dictator"],
            ["49", "Caesar crosses the Rubicon"],
            ["27", "Augustus becomes first emperor"],
          ],
        },
      },
    ],
    flashcards: [
      { id: "fc-11", front: "Who were the Gracchi brothers?", back: "Tiberius and Gaius Gracchus, Roman reformers who pushed land redistribution and were both killed for it.", learned: false, favorite: false },
      { id: "fc-12", front: "What river did Caesar cross to trigger civil war?", back: "The Rubicon.", learned: true, favorite: false },
    ],
    resources: [{ id: "r-7", title: "The History of Rome podcast, ep. 21-27", type: "article", url: "#" }],
  },
];
