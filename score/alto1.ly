\version "2.24.3"
#(define instr-name "Alto Saxophone 1")
creditMarkup = \markup { \line {
  \right-column { "Michael Wilshaw" "Michael A.Deighan" "小倉大志" }
  \hspace #1.6
  \left-column { \translate #'(0 . -1.55) "作曲" \null "編曲" }
} }
#(define credit-y 5.3)
\include "common.ily"
\include "glyphs.ily"
\include "alto1_music.ily"
\score { \new Staff \altoOne \layout { \customGlyphs } }
