------------------------- MODULE Credit -------------------------
EXTENDS Naturals, FiniteSets
CONSTANT Flight
VARIABLES policy, seen, rx, probe, sent, valid, done
vars == <<policy,seen,rx,probe,sent,valid,done>>
Parts == {1,2}
Init == /\ policy \in 0..2 /\ seen = {} /\ rx = 0 /\ probe = 0
        /\ sent = 0 /\ valid = FALSE /\ done = FALSE
(* Successful Initial delivery. A repeated receive after rx saturates
   gives no extra usable credit. Failed deliveries are stuttering steps. *)
Read(x) ==
  /\ ~valid /\ x \in Parts
  /\ seen' = seen \cup {x}
  /\ rx' = IF rx < Flight+1 THEN rx+1 ELSE rx
  /\ LET gap == (x=2 /\ 1 \notin seen)
         dup == x \in seen
         strict == dup /\ ~gap
         allow == CASE policy=0 -> gap \/ dup
                     [] policy=1 -> strict
                     [] OTHER -> dup
     IN probe' = IF allow THEN 1 ELSE probe
  /\ UNCHANGED <<policy,sent,valid,done>>
Write ==
  /\ seen = Parts /\ sent < Flight /\ (valid \/ sent + probe < 3*rx)
  /\ sent' = sent + 1 /\ UNCHANGED <<policy,seen,rx,probe,valid,done>>
Validate ==
  /\ ~valid /\ sent > 0 /\ valid' = TRUE
  /\ UNCHANGED <<policy,seen,rx,probe,sent,done>>
Finish ==
  /\ valid /\ sent=Flight /\ ~done /\ done'=TRUE
  /\ UNCHANGED <<policy,seen,rx,probe,sent,valid>>
Next == Read(1) \/ Read(2) \/ Write \/ Validate \/ Finish
Spec == Init /\ [][Next]_vars /\ WF_vars(Read(1)) /\ WF_vars(Read(2))
        /\ WF_vars(Write) /\ WF_vars(Validate) /\ WF_vars(Finish)
Safe == valid \/ sent+probe <= 3*rx
Progress == <>done
================================================================
