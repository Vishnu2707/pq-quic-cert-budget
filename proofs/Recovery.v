From Coq Require Import List Bool Arith Permutation.
Import ListNotations.
Definition bitmap := nat -> bool.
Definition mark (v:bitmap) (a:nat) : bitmap :=
 fun i => v i || Nat.eqb i a.
Fixpoint scan (xs:list nat) (v:bitmap) (fresh:bool) : bitmap * bool :=
 match xs with
 | [] => (v,fresh)
 | a::rest => scan rest (mark v a) (fresh || negb (v a))
 end.
Definition covered (v:bitmap) (xs:list nat) :=
 forall i, In i xs -> v i = true.

Theorem union_spec xs v f i :
 fst (scan xs v f) i = true <-> v i = true \/ In i xs.
Proof.
 revert v f. induction xs as [|a xs IH]; intros v f; simpl.
 - tauto.
 - rewrite IH. unfold mark. rewrite orb_true_iff, Nat.eqb_eq.
   split; intros H; destruct H as [[H|H]|H] || destruct H as [H|[H|H]]; intuition congruence.
Qed.

Theorem duplicate_spec xs v f :
 snd (scan xs v f) = false <-> f = false /\ covered v xs.
Proof.
 revert v f. induction xs as [|a xs IH]; intros v f; simpl.
 - unfold covered. simpl. intuition.
 - rewrite IH, orb_false_iff, negb_false_iff. unfold covered,mark. simpl.
   split.
   + intros [[F A] R]. split; auto. intros i [E|I].
     * now subst.
     * specialize (R i I). apply orb_true_iff in R. destruct R as [V|E]; auto.
       apply Nat.eqb_eq in E. now subst.
   + intros [F R]. split.
     * split; auto.
     * intros i I. apply orb_true_iff. left. apply R. now right.
Qed.

Theorem compose xs ys v f :
 scan (xs++ys) v f = scan ys (fst (scan xs v f)) (snd (scan xs v f)).
Proof. revert v f. induction xs; intros; simpl; auto. Qed.

Theorem fresh_spec xs v :
 snd (scan xs v false) = true <-> exists i, In i xs /\ v i = false.
Proof.
 split.
 - intros T. destruct (existsb (fun i => negb (v i)) xs) eqn:E.
   + apply existsb_exists in E. destruct E as [i [I N]]. exists i.
     split; auto. now apply negb_true_iff.
   + exfalso. assert (snd (scan xs v false) = false).
     { apply duplicate_spec. split; auto. intros i I. destruct (v i) eqn:V; auto.
       assert (existsb (fun i => negb (v i)) xs = true).
       { apply existsb_exists. exists i. split; auto. now rewrite V. } congruence. }
     congruence.
 - intros [i [I V]]. destruct (snd (scan xs v false)) eqn:E; auto.
   apply duplicate_spec in E. destruct E as [_ R]. unfold covered in R.
   specialize (R i I). congruence.
Qed.

Theorem equivalent_offsets xs ys v :
 (forall i, In i xs <-> In i ys) ->
 snd (scan xs v false) = snd (scan ys v false) /\
 (forall i, fst (scan xs v false) i = fst (scan ys v false) i).
Proof.
 intros E. split.
 - apply eq_true_iff_eq. rewrite !fresh_spec. split; intros [i [H V]]; exists i; firstorder.
 - intros i. apply eq_true_iff_eq. rewrite !union_spec. firstorder.
Qed.

Theorem replay xs v :
 snd (scan xs (fst (scan xs v false)) false) = false.
Proof. apply duplicate_spec. split; auto. intros i I. apply union_spec. now right. Qed.
Print Assumptions union_spec.
Print Assumptions duplicate_spec.
Print Assumptions compose.
Print Assumptions fresh_spec.
Print Assumptions equivalent_offsets.
Print Assumptions replay.

Definition suppress (eligible overflow:bool) (v:bitmap) (xs:list nat) :=
 eligible && negb overflow && snd (scan xs v false).
Theorem guard_spec e o v xs :
 suppress e o v xs = true <->
 e = true /\ o = false /\ exists i, In i xs /\ v i = false.
Proof. unfold suppress. rewrite !andb_true_iff, negb_true_iff, fresh_spec. tauto. Qed.

Definition empty : bitmap := fun _ => false.
Theorem history_spec prior xs :
 suppress true false (fst (scan prior empty false)) xs = true <->
 exists i, In i xs /\ ~ In i prior.
Proof.
 rewrite guard_spec. split.
 - intros [_ [_ [i [I H]]]]. exists i. split; auto. intro K.
   assert (fst (scan prior empty false) i = true).
   { apply union_spec. now right. } congruence.
 - intros [i [I H]]. split; auto. split; auto. exists i. split; auto.
   destruct (fst (scan prior empty false) i) eqn:E; auto.
   apply union_spec in E. unfold empty in E. intuition congruence.
Qed.

Theorem split_frames chunks v f :
 fold_left (fun s xs => scan xs (fst s) (snd s)) chunks (v,f) =
 scan (concat chunks) v f.
Proof.
 revert v f. induction chunks as [|a chunks IH]; intros; simpl; auto.
 rewrite compose. destruct (scan a v f) as [w g]. simpl. apply IH.
Qed.
Print Assumptions guard_spec.
Print Assumptions history_spec.
Print Assumptions split_frames.
