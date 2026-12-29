\version "2.24.3"
#(define instr-name "Alto Saxophone 1")
#(define credit-lines (list "Michael Wilshaw & Michael A.Deighan　作曲" "小倉大志　編曲"))
#(define credit-y 6.2)
\include "common.ily"
\include "glyphs.ily"
\include "alto1_music.ily"
\score { \new Staff \altoOne \layout { \customGlyphs } }
