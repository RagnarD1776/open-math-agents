import HeavyWeightedPairsRep0
import HeavyWeightedPairsRep1
import HeavyWeightedPairsRep2
import HeavyWeightedPairsRep3
import HeavyWeightedPairsRep4
import HeavyWeightedPairsRep5
import HeavyWeightedPairsRep6
import HeavyWeightedPairsRep7
import HeavyWeightedPairsRep8
import HeavyWeightedPairsRep9
import HeavyWeightedPairsRep10
import HeavyWeightedPairsRep11
import HeavyWeightedPairsRep12
import HeavyWeightedPairsRep13
import HeavyWeightedPairsRep14
import HeavyWeightedPairsRep15
import HeavyWeightedPairsRep16
import HeavyWeightedPairsRep17
import HeavyWeightedPairsRep18
import HeavyWeightedPairsRep19
import HeavyWeightedPairsRep20
import HeavyWeightedPairsRep21
import HeavyWeightedPairsRep22
import HeavyWeightedPairsRep23

namespace HeavyWeightedPairs

theorem heavy_weighted_pairs :
    ∀ t : Fin 24, ∀ x : Fin 13 → ℕ,
      (∀ i, 1 ≤ x i) → (∑ i, x i) = 22 →
      (∃ i, 3 ≤ x i) → ∃ mask, cost t x mask ≤ 17 := by
  intro t x hpos hmass hheavy
  fin_cases t
  · exact HWPRep0.heavy_weighted_pairs_rep0 x hpos hmass hheavy
  · exact HWPRep1.heavy_weighted_pairs_rep1 x hpos hmass hheavy
  · exact HWPRep2.heavy_weighted_pairs_rep2 x hpos hmass hheavy
  · exact HWPRep3.heavy_weighted_pairs_rep3 x hpos hmass hheavy
  · exact HWPRep4.heavy_weighted_pairs_rep4 x hpos hmass hheavy
  · exact HWPRep5.heavy_weighted_pairs_rep5 x hpos hmass hheavy
  · exact HWPRep6.heavy_weighted_pairs_rep6 x hpos hmass hheavy
  · exact HWPRep7.heavy_weighted_pairs_rep7 x hpos hmass hheavy
  · exact HWPRep8.heavy_weighted_pairs_rep8 x hpos hmass hheavy
  · exact HWPRep9.heavy_weighted_pairs_rep9 x hpos hmass hheavy
  · exact HWPRep10.heavy_weighted_pairs_rep10 x hpos hmass hheavy
  · exact HWPRep11.heavy_weighted_pairs_rep11 x hpos hmass hheavy
  · exact HWPRep12.heavy_weighted_pairs_rep12 x hpos hmass hheavy
  · exact HWPRep13.heavy_weighted_pairs_rep13 x hpos hmass hheavy
  · exact HWPRep14.heavy_weighted_pairs_rep14 x hpos hmass hheavy
  · exact HWPRep15.heavy_weighted_pairs_rep15 x hpos hmass hheavy
  · exact HWPRep16.heavy_weighted_pairs_rep16 x hpos hmass hheavy
  · exact HWPRep17.heavy_weighted_pairs_rep17 x hpos hmass hheavy
  · exact HWPRep18.heavy_weighted_pairs_rep18 x hpos hmass hheavy
  · exact HWPRep19.heavy_weighted_pairs_rep19 x hpos hmass hheavy
  · exact HWPRep20.heavy_weighted_pairs_rep20 x hpos hmass hheavy
  · exact HWPRep21.heavy_weighted_pairs_rep21 x hpos hmass hheavy
  · exact HWPRep22.heavy_weighted_pairs_rep22 x hpos hmass hheavy
  · exact HWPRep23.heavy_weighted_pairs_rep23 x hpos hmass hheavy

end HeavyWeightedPairs
