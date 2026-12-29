From Coq Require Import List Bool Arith Lia.
Require Import Recovery.
Import ListNotations.

(* a is the inclusive start, len counts iterations. *)
Fixpoint loop (a len:nat) (v:bitmap) (f:bool) : bitmap * bool :=
 match len with
 | 0 => (v,f)
 | S n => loop (S a) n (mark v a) (f || negb (v a))
 end.
Theorem interval_refines a len v f :
 loop a len v f = scan (seq a len) v f.
Proof. revert a v f. induction len; intros; simpl; auto. Qed.

Section bounded.
Variable L:nat.
Definition span := (nat * nat)%type.
Definition reject (p:span) := L <? snd p.
Definition offsets (p:span) :=
 if reject p then [] else seq (fst p) (snd p - fst p).
Definition visits (rs:list span) := flat_map offsets rs.
Fixpoint observe (rs:list span) (v:bitmap) (f o:bool) : (bitmap*bool)*bool :=
 match rs with
 | [] => ((v,f),o)
 | p::ps =>
   if reject p then observe ps v f true
   else let '(w,g):=loop (fst p) (snd p-fst p) v f in observe ps w g o
 end.
Theorem frames_refine rs v f o :
 observe rs v f o = (scan (visits rs) v f, o || existsb reject rs).
Proof.
 revert v f o. induction rs as [|p ps IH]; intros.
 - simpl. now rewrite orb_false_r.
 - change ((if reject p then observe ps v f true else
    let '(w,g):=loop (fst p) (snd p-fst p) v f in observe ps w g o)
   = (scan (offsets p ++ visits ps) v f, o || (reject p || existsb reject ps))).
   unfold offsets at 1. destruct (reject p) eqn:E.
   + rewrite IH. destruct o; reflexivity.
   + rewrite interval_refines,compose.
     destruct (scan (seq (fst p) (snd p - fst p)) v f). simpl. apply IH.
Qed.
Lemma visited_bound rs i : In i (visits rs) -> i < L.
Proof.
 unfold visits. rewrite in_flat_map. intros [p [_ H]]. unfold offsets in H.
 destruct (reject p) eqn:E; [contradiction|].
 unfold reject in E. apply Nat.ltb_ge in E. apply in_seq in H. lia.
Qed.

Definition next rs v := fst (scan (visits rs) v false).
Definition stuck rs o := o || existsb reject rs.
Definition skip rs v o e := suppress e (stuck rs o) v (visits rs).
Theorem read_spec rs v o e :
 let '(s,b) := observe rs v false o in
 (e && negb b && snd s) = true <->
 e=true /\ o=false /\ (forall p, In p rs -> snd p <= L) /\
 exists i, In i (visits rs) /\ v i=false.
Proof.
 rewrite frames_refine. simpl.
 rewrite !andb_true_iff,negb_true_iff,orb_false_iff,fresh_spec.
 assert (existsb reject rs=false <-> forall p, In p rs -> snd p<=L).
 { split.
   - intros H p I. apply Nat.ltb_ge. change (reject p=false).
     destruct (reject p) eqn:E; auto.
     assert (existsb reject rs=true) by (apply existsb_exists; eauto). congruence.
   - intro H. destruct (existsb reject rs) eqn:E; auto. apply existsb_exists in E.
     destruct E as [p [I T]]. unfold reject in T. apply Nat.ltb_lt in T.
     specialize (H p I). lia. }
 tauto.
Qed.

(* Counting zero bits avoids an assumption about independence of arrivals. *)
Definition holes (v:bitmap) xs := length (filter (fun i=>negb (v i)) xs).
Lemma monotone rs v i : v i = true -> next rs v i=true.
Proof. intros H. apply union_spec. auto. Qed.
Lemma fewer rs v xs : holes (next rs v) xs <= holes v xs.
Proof.
 unfold holes. induction xs as [|a ys IH]; simpl; auto.
 destruct (v a) eqn:E.
 - rewrite (monotone rs v a E); simpl; lia.
 - destruct (next rs v a); simpl; lia.
Qed.
Lemma strict rs v i xs :
 In i xs -> v i=false -> In i (visits rs) ->
 holes (next rs v) xs < holes v xs.
Proof.
 intros I E V. assert (next rs v i=true) as F by (apply union_spec; auto).
 induction xs as [|a ys IH]; [contradiction|].
 destruct I as [H|H].
 - subst a. unfold holes. simpl. rewrite E,F. simpl.
   apply Nat.lt_succ_r. exact (fewer rs v ys).
 - specialize (IH H). unfold holes in *. simpl. destruct (v a) eqn:A.
   + rewrite (monotone rs v a A); simpl; lia.
   + destruct (next rs v a); simpl; lia.
Qed.

Fixpoint count (ds:list (list span * bool)) (v:bitmap) (o:bool) : nat :=
 match ds with
 | [] => 0
 | (rs,e)::tl => (if skip rs v o e then 1 else 0)
                 + count tl (next rs v) (stuck rs o)
 end.
Theorem no_restart ds v : count ds v true=0.
Proof. revert v. induction ds as [|[rs e] tl IH]; intros; simpl; auto.
 unfold skip,suppress,stuck. simpl. destruct e; simpl; auto. Qed.

Theorem suppression_budget ds v o :
 count ds v o <= holes v (seq 0 L).
Proof.
 revert v o. induction ds as [|[rs e] tl IH]; intros.
 - simpl. lia.
 - simpl. specialize (IH (next rs v) (stuck rs o)).
   destruct (skip rs v o e) eqn:E.
   + apply guard_spec in E. destruct E as [_ [_ [i [I F]]]].
     assert (In i (seq 0 L)) as H by
       (apply in_seq; pose proof (visited_bound rs i I); lia).
     pose proof (strict rs v i _ H F I). lia.
   + pose proof (fewer rs v (seq 0 L)). lia.
Qed.
End bounded.
Print Assumptions interval_refines.
Print Assumptions frames_refine.
Print Assumptions read_spec.
Print Assumptions no_restart.
Print Assumptions suppression_budget.

(* A sufficient condition specific to the duplicate-end test. A single
   frame whose end is at/below the prior contiguous frontier is old. *)
Theorem single_frame_no_skip (L a b frontier:nat) (v:bitmap) (o e:bool) :
 (forall i, i<frontier -> v i=true) ->
 (e=true -> b<=frontier) ->
 skip L [(a,b)] v o e = false.
Proof.
 intros C D. destruct (skip L [(a,b)] v o e) eqn:E; auto.
 apply guard_spec in E. destruct E as [T [_ [i [I F]]]].
 apply D in T.
 unfold visits in I. simpl in I. rewrite app_nil_r in I.
 unfold offsets in I. destruct (reject L (a,b)); [contradiction|].
 apply in_seq in I. simpl in I. assert (i < frontier) by lia.
 specialize (C i H). congruence.
Qed.
Print Assumptions single_frame_no_skip.
