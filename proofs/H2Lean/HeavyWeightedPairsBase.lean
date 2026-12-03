import Mathlib

namespace HeavyWeightedPairs

open Finset

private def modelRows : Fin 24 → Fin 13 → ℕ :=
  ![
    ![5160, 1084, 6274, 2179, 4290, 195, 2608, 828, 7296, 5312, 771, 332, 789],
    ![4648, 828, 6210, 2115, 4290, 195, 1084, 2608, 7170, 1155, 832, 396, 277],
    ![4648, 828, 7170, 3075, 4290, 195, 1584, 2352, 5250, 2115, 332, 652, 277],
    ![5280, 1264, 4768, 752, 6154, 2063, 4362, 271, 2752, 1292, 2563, 1328, 85],
    ![6784, 2752, 4768, 752, 6408, 2316, 4362, 271, 1264, 1039, 6912, 1075, 1109],
    ![5160, 1084, 4482, 451, 4866, 771, 6664, 2572, 2108, 1264, 2563, 1472, 85],
    ![5160, 1084, 4482, 451, 4866, 771, 4616, 2572, 2108, 1264, 2563, 5504, 2133],
    ![5280, 1264, 4992, 960, 4866, 771, 6154, 2063, 2108, 1084, 2563, 1472, 85],
    ![4256, 1264, 4992, 960, 4866, 771, 6154, 2063, 2108, 1084, 6658, 1472, 1109],
    ![5160, 1084, 6402, 2307, 4418, 451, 3120, 6688, 572, 1408, 579, 204, 149],
    ![5664, 1584, 6432, 2352, 4170, 79, 944, 7232, 1100, 2115, 387, 652, 149],
    ![4648, 572, 4290, 195, 5378, 1283, 3084, 1804, 2224, 2179, 240, 4928, 2069],
    ![5760, 1728, 6688, 2608, 5384, 1292, 6402, 2307, 752, 271, 2099, 1228, 85],
    ![7176, 3084, 4162, 115, 5640, 6408, 908, 7232, 1120, 2128, 403, 675, 181],
    ![5640, 1548, 4178, 115, 3084, 6408, 908, 7232, 1120, 2115, 403, 688, 165],
    ![4872, 908, 4194, 115, 7176, 1548, 2316, 7170, 1091, 2083, 432, 720, 149],
    ![4272, 240, 4656, 816, 2063, 1039, 6658, 1795, 6280, 204, 6304, 1360, 1349],
    ![4264, 172, 4418, 339, 7176, 3075, 1548, 1795, 2188, 6336, 240, 816, 533],
    ![4752, 752, 7808, 2848, 3075, 5130, 6402, 263, 1224, 15, 308, 92, 101],
    ![5696, 1728, 736, 3712, 2848, 5140, 2311, 4366, 1232, 31, 299, 4184, 2209],
    ![4864, 2848, 736, 3712, 5696, 5126, 2324, 4364, 1219, 31, 312, 4170, 2225],
    ![4872, 780, 4146, 51, 1164, 2124, 5664, 6672, 3075, 195, 336, 416, 197],
    ![4400, 1856, 2440, 5636, 2561, 1153, 6274, 612, 7, 154, 2090, 1108, 73],
    ![480, 720, 5200, 6464, 294, 2577, 15, 6147, 1049, 5154, 2820, 1192, 652]
  ]

def model (t : Fin 24) (i j : Fin 13) : Bool :=
  (modelRows t i).testBit j.val

private lemma model_symm : ∀ t i j, model t i j = model t j i := by
  decide +kernel

private lemma model_irrefl : ∀ t i, model t i i = false := by
  decide +kernel

def out (t : Fin 24) (mask : ℕ) (i : Fin 13) : Finset (Fin 13) :=
  univ.filter (fun j =>
    i ≤ j ∧ model t i j = true ∧ mask.testBit i.val = mask.testBit j.val)

def inn (t : Fin 24) (mask : ℕ) (j : Fin 13) : Finset (Fin 13) :=
  univ.filter (fun i =>
    i < j ∧ model t j i = true ∧ mask.testBit i.val = mask.testBit j.val)

private lemma out_flip (t : Fin 24) (mask : ℕ) (i j : Fin 13) :
    j ∈ out t mask i ↔ i ∈ inn t mask j := by
  by_cases hij : i = j
  · subst j
    simp [out, inn, model_irrefl]
  · have hs := model_symm t i j
    simp only [out, inn, mem_filter, mem_univ, true_and]
    constructor
    · rintro ⟨hle, hadj, hbits⟩
      exact ⟨lt_of_le_of_ne hle hij, hs.symm.trans hadj, hbits⟩
    · rintro ⟨hlt, hadj, hbits⟩
      exact ⟨le_of_lt hlt, hs.trans hadj, hbits⟩

def cost (t : Fin 24) (x : Fin 13 → ℕ) (mask : ℕ) : ℕ :=
  ∑ i, x i * ∑ j ∈ out t mask i, x j

def boxBound (t : Fin 24) (lo hi : Fin 13 → ℕ) (mask threshold : ℕ) : ℕ :=
  threshold * (22 - ∑ i, lo i) +
    ∑ i, (lo i * (∑ j ∈ out t mask i, lo j) +
      (hi i - lo i) *
        ((∑ j ∈ out t mask i, hi j) + (∑ j ∈ inn t mask i, lo j) - threshold))

def tightenLow (lo hi : Fin 13 → ℕ) : Fin 13 → ℕ :=
  fun i => max (lo i) (22 + hi i - ∑ j, hi j)

def tightenHigh (lo hi : Fin 13 → ℕ) : Fin 13 → ℕ :=
  fun i => min (hi i) (22 + lo i - ∑ j, lo j)

private lemma tighten (x lo hi : Fin 13 → ℕ) (mass : ∑ i, x i = 22)
    (low : ∀ i, lo i ≤ x i) (high : ∀ i, x i ≤ hi i) (i : Fin 13) :
    max (lo i) (22 + hi i - (∑ j, hi j)) ≤ x i ∧
      x i ≤ min (hi i) (22 + lo i - (∑ j, lo j)) := by
  have sl := sum_erase_add univ lo (mem_univ i)
  have sh := sum_erase_add univ hi (mem_univ i)
  have sx := sum_erase_add univ x (mem_univ i)
  have al := sum_le_sum (s := univ.erase i) (fun j _ => low j)
  have au := sum_le_sum (s := univ.erase i) (fun j _ => high j)
  exact ⟨max_le (low i) (by omega), le_min (high i) (by omega)⟩

private lemma upper_stars (out inn : Fin 13 → Finset (Fin 13))
    (flip : ∀ i j, j ∈ out i ↔ i ∈ inn j)
    (x lo h : Fin 13 → ℕ) (low : ∀ i, lo i ≤ x i) (high : ∀ i, x i ≤ h i)
    (mass : ∑ i, x i = 22) (t : ℕ) :
    (∑ i, x i * (∑ j ∈ out i, x j)) ≤
      t * (22 - ∑ i, lo i) +
        ∑ i, (lo i * (∑ j ∈ out i, lo j) +
          (h i - lo i) * ((∑ j ∈ out i, h j) + (∑ j ∈ inn i, lo j) - t)) := by
  let d (i : Fin 13) := x i - lo i
  let w (i : Fin 13) := (∑ j ∈ out i, h j) + (∑ j ∈ inn i, lo j)
  have hd (i) : lo i + d i = x i := Nat.add_sub_of_le (low i)
  have cap (i) : d i ≤ h i - lo i := Nat.sub_le_sub_right (high i) _
  have sd : (∑ i, d i) = 22 - ∑ i, lo i := by
    have hs : (∑ i, lo i) + (∑ i, d i) = 22 := by
      rw [← sum_add_distrib]
      simpa only [hd] using mass
    omega
  have transpose : (∑ i, lo i * (∑ j ∈ out i, d j)) =
      ∑ j, d j * (∑ i ∈ inn j, lo i) := by
    have row (i) : lo i * (∑ j ∈ out i, d j) =
        ∑ j, if j ∈ out i then lo i * d j else 0 := by
      rw [mul_sum, ← sum_filter]
      simp
    have col (j) : d j * (∑ i ∈ inn j, lo i) =
        ∑ i, if i ∈ inn j then lo i * d j else 0 := by
      rw [mul_sum, ← sum_filter]
      simp [Nat.mul_comm]
    simp_rw [row, col, flip]
    rw [sum_comm]
  have est (i) : x i * (∑ j ∈ out i, x j) ≤
      lo i * (∑ j ∈ out i, lo j) +
        (lo i * (∑ j ∈ out i, d j) + d i * (∑ j ∈ out i, h j)) := by
    calc
      _ = lo i * (∑ j ∈ out i, x j) + d i * (∑ j ∈ out i, x j) := by
        rw [← add_mul, hd]
      _ ≤ lo i * (∑ j ∈ out i, x j) + d i * (∑ j ∈ out i, h j) :=
        Nat.add_le_add_left (Nat.mul_le_mul_left _ (sum_le_sum (fun j _ => high j))) _
      _ = _ := by
        have hs : (∑ j ∈ out i, x j) =
            (∑ j ∈ out i, lo j) + (∑ j ∈ out i, d j) := by
          rw [← sum_add_distrib]
          simp only [hd]
        rw [hs, mul_add, Nat.add_assoc]
  have dual (i) : d i * w i ≤ t * d i + (h i - lo i) * (w i - t) := by
    by_cases ht : w i ≤ t
    · simpa [Nat.sub_eq_zero_of_le ht, Nat.mul_comm (d i)] using
        Nat.mul_le_mul_left (d i) ht
    · have eq : t + (w i - t) = w i := Nat.add_sub_of_le (by omega)
      calc
        _ = t * d i + d i * (w i - t) := by
          rw [Nat.mul_comm t (d i), ← mul_add, eq]
        _ ≤ _ := by
          gcongr
          exact cap _
  calc
    _ ≤ _ := sum_le_sum (fun i _ => est i)
    _ = (∑ i, lo i * (∑ j ∈ out i, lo j)) + (∑ i, d i * w i) := by
      simp only [w, mul_add, sum_add_distrib, transpose]
      omega
    _ ≤ (∑ i, lo i * (∑ j ∈ out i, lo j)) +
        (∑ i, (t * d i + (h i - lo i) * (w i - t))) :=
      Nat.add_le_add_left (sum_le_sum (fun i _ => dual i)) _
    _ = _ := by
      simp only [sum_add_distrib, ← mul_sum, sd, w]
      omega

inductive Node where
  | empty
  | leaf (mask threshold : ℕ)
  | split (coord : Fin 13) (pivot : ℕ) (left right : Node)
deriving DecidableEq

def validCheck (t : Fin 24) (lo hi : Fin 13 → ℕ) : Node → Bool
  | .empty =>
      let low := tightenLow lo hi
      let high := tightenHigh lo hi
      decide ((∃ i, high i < low i) ∨ 22 < ∑ i, low i ∨ ∑ i, high i < 22)
  | .leaf mask threshold =>
      let low := tightenLow lo hi
      let high := tightenHigh lo hi
      decide (mask < 8192 ∧ boxBound t low high mask threshold ≤ 17)
  | .split coord pivot left right =>
      let low := tightenLow lo hi
      let high := tightenHigh lo hi
      decide (low coord ≤ pivot ∧ pivot < high coord) &&
        (validCheck t low (Function.update high coord pivot) left &&
          validCheck t (Function.update low coord (pivot + 1)) high right)

private lemma tightened (x lo hi : Fin 13 → ℕ)
    (mass : ∑ i, x i = 22) (low : ∀ i, lo i ≤ x i) (high : ∀ i, x i ≤ hi i)
    (i : Fin 13) :
    tightenLow lo hi i ≤ x i ∧ x i ≤ tightenHigh lo hi i := by
  simpa [tightenLow, tightenHigh] using tighten x lo hi mass low high i

theorem validCheck_sound (t : Fin 24) (lo hi : Fin 13 → ℕ) (tree : Node) :
    validCheck t lo hi tree = true →
    ∀ x, (∀ i, lo i ≤ x i) → (∀ i, x i ≤ hi i) → (∑ i, x i) = 22 →
      ∃ mask, cost t x mask ≤ 17 := by
  induction tree generalizing lo hi with
  | empty =>
      intro hvalid x hlo hhi hmass
      change decide
        ((∃ i, tightenHigh lo hi i < tightenLow lo hi i) ∨
          22 < ∑ i, tightenLow lo hi i ∨ ∑ i, tightenHigh lo hi i < 22) = true at hvalid
      have hbad :
          (∃ i, tightenHigh lo hi i < tightenLow lo hi i) ∨
            22 < ∑ i, tightenLow lo hi i ∨ ∑ i, tightenHigh lo hi i < 22 := by
        simpa only [decide_eq_true_eq] using hvalid
      have ht (i : Fin 13) := tightened x lo hi hmass hlo hhi i
      rcases hbad with hbad | hrest
      · obtain ⟨i, hbad⟩ := hbad
        exfalso
        exact (Nat.not_lt_of_ge (le_trans (ht i).1 (ht i).2)) hbad
      · rcases hrest with hbad | hbad
        · have hs := sum_le_sum (fun i (_ : i ∈ univ) => (ht i).1)
          rw [hmass] at hs
          exfalso
          exact (Nat.not_lt_of_ge hs) hbad
        · have hs := sum_le_sum (fun i (_ : i ∈ univ) => (ht i).2)
          rw [hmass] at hs
          exfalso
          exact (Nat.not_lt_of_ge hs) hbad
  | leaf mask threshold =>
      intro hvalid x hlo hhi hmass
      change decide
        (mask < 8192 ∧ boxBound t (tightenLow lo hi) (tightenHigh lo hi)
          mask threshold ≤ 17) = true at hvalid
      have hcert : mask < 8192 ∧
          boxBound t (tightenLow lo hi) (tightenHigh lo hi) mask threshold ≤ 17 := by
        simpa only [decide_eq_true_eq] using hvalid
      rcases hcert with ⟨_, hbound⟩
      have ht (i : Fin 13) := tightened x lo hi hmass hlo hhi i
      have hstars := upper_stars (out t mask) (inn t mask) (out_flip t mask)
        x (tightenLow lo hi) (tightenHigh lo hi)
        (fun i => (ht i).1) (fun i => (ht i).2) hmass threshold
      refine ⟨mask, ?_⟩
      simpa [cost, boxBound] using hstars.trans hbound
  | split coord pivot left right ihLeft ihRight =>
      intro hvalid x hlo hhi hmass
      change
        (decide
          (tightenLow lo hi coord ≤ pivot ∧ pivot < tightenHigh lo hi coord) &&
          (validCheck t (tightenLow lo hi)
              (Function.update (tightenHigh lo hi) coord pivot) left &&
            validCheck t (Function.update (tightenLow lo hi) coord (pivot + 1))
              (tightenHigh lo hi) right)) = true at hvalid
      simp only [Bool.and_eq_true, decide_eq_true_eq] at hvalid
      rcases hvalid with ⟨⟨hpivotLow, hpivotHigh⟩, ⟨hleft, hright⟩⟩
      have ht (i : Fin 13) := tightened x lo hi hmass hlo hhi i
      by_cases hside : x coord ≤ pivot
      · have hleftHigh : ∀ i, x i ≤ Function.update (tightenHigh lo hi) coord pivot i := by
          intro i
          by_cases h : i = coord
          · subst i
            simpa using hside
          · simpa [Function.update, h] using (ht i).2
        exact ihLeft _ _ hleft x (fun i => (ht i).1) hleftHigh hmass
      · have hrightLow :
            ∀ i, Function.update (tightenLow lo hi) coord (pivot + 1) i ≤ x i := by
          intro i
          by_cases h : i = coord
          · subst i
            simp [Function.update]
            omega
          · simpa [Function.update, h] using (ht i).1
        exact ihRight _ _ hright x hrightLow (fun i => (ht i).2) hmass

def rootLow (r : Fin 13) : Fin 13 → ℕ :=
  fun i => if i = r then 3 else 1

def rootHigh (r : Fin 13) : Fin 13 → ℕ :=
  fun i => if i < r then 2 else 10

theorem certified_root_sound (t : Fin 24) (r : Fin 13) (tree : Node)
    (hvalid : validCheck t (rootLow r) (rootHigh r) tree = true) :
    ∀ x : Fin 13 → ℕ, (∀ i, 1 ≤ x i) → (∑ i, x i) = 22 →
      (∀ j, j < r → x j ≤ 2) → 3 ≤ x r → ∃ mask, cost t x mask ≤ 17 := by
  intro x hpos hmass hprefix hheavy
  have hlo : ∀ i, rootLow r i ≤ x i := by
    intro i
    by_cases hi : i = r
    · subst i
      simp [rootLow]
      exact hheavy
    · simp [rootLow, hi]
      exact hpos i
  have hhi : ∀ i, x i ≤ rootHigh r i := by
    intro i
    by_cases hi : i < r
    · simpa [rootHigh, hi] using hprefix i hi
    · have hten : x i ≤ 10 := by
        have hothers : 12 ≤ ∑ j ∈ univ.erase i, x j := by
          calc
            12 = ∑ j ∈ univ.erase i, (1 : ℕ) := by simp
            _ ≤ ∑ j ∈ univ.erase i, x j :=
              sum_le_sum (fun j _ => hpos j)
        have htotal : (∑ j ∈ univ.erase i, x j) + x i = 22 := by
          calc
            _ = ∑ j, x j := sum_erase_add univ x (mem_univ i)
            _ = 22 := hmass
        omega
      simpa [rootHigh, hi] using hten
  exact validCheck_sound t (rootLow r) (rootHigh r) tree hvalid
    x hlo hhi hmass

theorem roots_partition (x : Fin 13 → ℕ) :
    (∃ i, 3 ≤ x i) ↔
      ∃ r : Fin 13, 3 ≤ x r ∧ ∀ j, j < r → x j ≤ 2 := by
  constructor
  · intro hheavy
    let heavy : Finset (Fin 13) := univ.filter (fun i => 3 ≤ x i)
    have hnonempty : heavy.Nonempty := by
      rcases hheavy with ⟨i, hi⟩
      exact ⟨i, mem_filter.mpr ⟨mem_univ i, hi⟩⟩
    let r := heavy.min' hnonempty
    have hrmem : r ∈ heavy := Finset.min'_mem heavy hnonempty
    refine ⟨r, (mem_filter.mp hrmem).2, ?_⟩
    intro j hj
    by_contra hjnot
    have hjheavy : 3 ≤ x j := by omega
    have hjmem : j ∈ heavy := mem_filter.mpr ⟨mem_univ j, hjheavy⟩
    have hrle : r ≤ j := Finset.min'_le heavy j hjmem
    omega
  · rintro ⟨r, hr, _⟩
    exact ⟨r, hr⟩

end HeavyWeightedPairs
