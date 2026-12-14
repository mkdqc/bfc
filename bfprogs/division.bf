; https://gist.github.com/mkdqc/397e3862ed7bc21fee0ea766a4a3b054

>>>>
<,<,<,<, ; Get n1 n0 d1 and d0
>>>>
; Get digit
+++ +++
[
  -
  < ---- ----
  < ---- ----
  < ---- ----
  < ---- ----
  >>>>
]
; Get numbers
<
[
  -
  < +++++ +++++ >
]
<<
[
  -
  < +++++ +++++ >
]
>
; Dividing
[
  -
  >+
  [ ; Copies #3 to #4 #5
   -
   >+
   >+
   <<
  ]
  >
  [ ; move #4 to #3
    -
    < + >
   ]
   <<<<
   [ ; Move #0 to #1 and substract #0 to #4
    -
    >+
    >>-
    <<<
   ]
   >
   [ ; Move #1 to #0
     -
     < + >
   ]
   >>
   
   ; test
   >-<
   [
    [+] ; fix the test(?)
    > + < ; fix the mark
   ]>
   [
     >> + << ; add one to the ten
     + ; fix the mark
     >[-]< ; get rid of the substracted(s)
   ]
   >
   [ ; Fix the substracted(s)
    -
    << + >>
   ]
   <<<
]<<[-] ; Clean #0
>>> >>>
[
  -
  <<< <<< + >>> >>>
]
<<<
[
  -
  >>>>> + <<<<<
]
<<< ; go to #0
; Divide #0 by 10
[
  -
  >+
  [ ; Copy #1 to #2 and #3
    -
    >+>+
    <<
  ]>
  [ ; Move #2 to #1
    -
    < + >
  ]<
  ----- ----- ; Substract 10
  >-<
  [
    [+] ; fix #1
    > + < ; remove the mark #2
  ]>
  [
    >> + <<
    +
    >[-]<
  ]
  >
  ; Fix the substracted
  [
    -
    << + >>
  ]
  <<<
]
; Organize for printing
>>>> ; move #5 to #0
[
  -
  <<<< + >>>>
]
<
; Add 34 to #1
++
[
  -
  <+++++
   +++++
   +++++
   ++>
]
>
; Add 10 to #2
++
[
  -
  < +++++ >
]
; Move #8 to #4
>>>>
[
  -
  <<<< + >>>>
]
<<<<
; Divide #4 by 10
[
  -
  >+
  [ ; Copy #5 to #6 and #7
    -
    >+>+
    <<
  ]>
  [ ; Move #6 to #5
    -
    < + >
  ]<
  ----- ----- ; Substract 10
  >-<
  [
    [+] ; fix #5
    > + < ; remove the mark #6
  ]>
  [
    >> + <<
    +
    >[-]<
  ]
  >
  ; Fix the substracted
  [
    -
    << + >>
  ]
  <<<
]
; Move #8 to #4
>>>>
[
  -
  <<<< + >>>>
]
; Add 48 to #0 to #5
<<
+++ +++
[
  -
  < ++++ ++++
  < ++++ ++++
  < ++++ ++++
  < ++++ ++++
  < ++++ ++++
  < ++++ ++++
  >>> >>>
]
; Print everything
<<< <<<
.>.>.>.>.>
