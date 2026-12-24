### **Research Note: Cobordism, Higher Category Theory, and Quantum Field Theory**

**Source:** Jonathan Gorard (@getjonwithit) Twitter Thread, 2025.07.21
**Classification:** Foundational Physics; Theoretical Framework

---

#### **Abstract**

This document summarizes a theoretical physics framework that uses the mathematical concept of "cobordism" to formalize Quantum Field Theory (QFT). The approach begins with an intuitive topological question—"How many holes does a straw have?"—and builds to a sophisticated model where the time evolution of quantum states is described by an infinite-dimensional structure known as a cobordism ∞-functor, equivalent to the QFT path integral.

---

#### **1. The Core Concept: Cobordism**

*   **Intuitive Analogy:** A straw intuitively has two holes (1D circles) at its ends. Topologically, it has one hole (it is homeomorphic to a punctured disk). The intuitive answer, however, provides a useful physical model.
*   **Cobordism Defined:** The two 1D circles are the *boundary* of the 2D cylinder that forms the straw. In mathematics, this relationship is a **cobordism**. Two n-dimensional manifolds are "cobordant" if they form the boundary of an (n+1)-dimensional manifold.

#### **2. Application to Non-Relativistic Quantum Mechanics (QM)**

*   Time evolution in standard QM can be framed as a simple cobordism.
*   **Objects (Manifolds):** Single moments in time (t1, t2) are treated as 0-dimensional manifolds.
*   **Morphisms (Cobordisms):** The time interval between them, `[t1, t2]`, is a 1-dimensional cobordism.
*   **The Functor:** This "cobordism category" is mapped to the category of quantum mechanics via a structure-preserving map (a functor):
    *   Each moment in time (0D manifold) maps to a vector space (the space of quantum states).
    *   Each time interval (1D cobordism) maps to a unitary operator (the time evolution described by the Schrödinger equation).

#### **3. Scaling to Relativistic Quantum Field Theory (QFT)**

*   To be relativistically invariant, the model must abandon single moments in time in favor of **simultaneity surfaces** (spacelike hypersurfaces).
*   **Objects (Manifolds):** The 0D moments are replaced with 3-dimensional spacelike hypersurfaces.
*   **Morphisms (Cobordisms):** The 1D time intervals are replaced with 4-dimensional spacetime volumes that connect the hypersurfaces.
*   The functor now describes a covariant version of QM, which is the foundation of a QFT.

#### **4. The Complication: Infinite Paths and Higher Categories**

*   A critical problem arises in the relativistic model: there is no single, unique spacetime volume (foliation) connecting two hypersurfaces. There is an infinite family of them, all related by smooth gauge transformations.
*   To account for this, the theory introduces **higher categories**. A gauge transformation relating two 4D spacetime foliations can itself be formalized as a **5-dimensional cobordism**—a "cobordism between cobordisms."
*   This recursive structure continues infinitely to account for all possible transformations: 6D cobordisms connect 5D ones, 7D connect 6D, and so on.

#### **5. The Path Integral as an ∞-Functor**

*   The final structure required to formalize QFT is a **cobordism ∞-category**, which contains manifolds and the infinite hierarchy of cobordisms between them.
*   The map from this structure to the quantum state spaces and their transformations is a **cobordism ∞-functor**.
*   In Quantum Field Theory, this specific ∞-functor is known as the **path integral**—the sum over all possible histories or paths.

#### **6. Current Status and Limitations**

*   This formalization program, pioneered by figures like Segal, Atiyah, Baez, and Lurie, is the most successful to date for axiomatizing QFT.
*   However, it currently only works for restricted cases, such as Topological Quantum Field Theory (TQFT) and Conformal Field Theory (CFT).
*   It remains an open question whether this framework can be successfully applied to the "real" QFTs relevant to our universe, such as Yang-Mills theories.