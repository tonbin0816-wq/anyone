\version "2.24.3"
#(define instr-name "Soprano Saxophone")
\include "common.ily"
\include "glyphs.ily"
\include "alto1_music.ily"
% アルト1(E♭管・記譜D dur)と同じ実音になるよう、B♭管ソプラノ用に記譜で完全5度下げる(D→G)。コード表記は実音なので移調しない。
\score { \new Staff \transpose d g, \altoOne \layout { \customGlyphs } }
