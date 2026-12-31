
% 体裁の基準: 「平成キッズコーナー」Alto Sax 1 (A4縦)
% 五線の線間 4.26pt = 1.50mm → 五線高さ 17.04pt
#(set-global-staff-size 17.04)

#(define (not-first-page layout props arg)
   (if (= (chain-assoc-get 'page:page-number props -1) 1)
       empty-stencil
       (interpret-markup layout props arg)))

#(define-markup-command (semibold layout props arg) (markup?)
  (let* ((st (interpret-markup layout props arg))
         (d 0.015))
    (ly:stencil-add
      st
      (ly:stencil-translate st (cons d 0))
      (ly:stencil-translate st (cons (- d) 0))
      (ly:stencil-translate st (cons 0 d))
      (ly:stencil-translate st (cons 0 (- d))))))
creditMarkup = \markup { \line {
  \right-column { "Michael Wilshaw" "Michael A.Deighan" "小倉大志" }
  \hspace #1.6
  \left-column { \translate #'(0 . -1.55) "作曲" \null "編曲" }
} }
#(define credit-y 5.3)
\paper {
  #(set-paper-size "a4")
  left-margin = 37.4\pt
  right-margin = 37.3\pt
  bottom-margin = 28\pt
  indent = 25.5\pt
  ragged-last = ##f
  ragged-bottom = ##t
  system-system-spacing = #'((basic-distance . 14.2) (minimum-distance . 10) (padding . 1) (stretchability . 0))
  top-system-spacing = #'((basic-distance . 16.2) (minimum-distance . 10) (padding . 1) (stretchability . 0))
  markup-system-spacing = #'((basic-distance . 12) (minimum-distance . 0) (padding . 0.5) (stretchability . 0))

  #(define fonts
     (set-global-fonts
      #:roman "P052"
      #:sans "Noto Sans CJK JP"
      #:typewriter "Noto Sans Mono CJK JP"
      #:factor (/ 17.04 20)))

  bookTitleMarkup = \markup {
    \overlay {
    \column {
      \vspace #2.318
      \fill-line { \abs-fontsize #14.6 #instr-name \null }
      \vspace #0.822
      \fill-line {
        \abs-fontsize #18.25 \override #'(font-name . "Noto Serif CJK JP Bold") "オー・シャンゼリゼ"
      }
      \vspace #0.16
      \fill-line { \abs-fontsize #12.1 "Aux Champs Elysées" }
      \vspace #1.795
    }
    \with-dimensions #'(0 . 0) #'(0 . 0) \column {
      \vspace #credit-y
      \fill-line { \null \override #'(font-name . "Noto Serif CJK JP Bold") \abs-fontsize #9.0 \creditMarkup }
    }
    }
  }
  scoreTitleMarkup = ##f
  top-margin = 0\pt
  header-height = 0\pt
  oddHeaderMarkup = \markup \on-the-fly #not-first-page \column { \vspace #1.2 \abs-fontsize #8.6 \fill-line {
    \null
    \concat { "Aux Champs Elysées - " \fromproperty #'page:page-number-string }
    #instr-name
  } }
  evenHeaderMarkup = \oddHeaderMarkup
  oddFooterMarkup = \markup { \null }
  evenFooterMarkup = \markup { \null }
}

\header { title = "x" tagline = ##f }

% ---- スウィング指示記号: 見本(添付)から取り出した形をそのまま使う ----
\include "glyph_data2.ily"
#(define (sw-st p) (make-path-stencil p 0 1 1 #t))
#(define sw-lift 3.9)
#(define sw-pair-st (sw-st p-sw-pair))
#(define sw-eq-st (sw-st p-sw-eq))
#(define sw-trip-st (sw-st p-sw-trip))
#(define sw-shift 4.83)
#(define (sw-lifted st) (ly:stencil-translate-axis st sw-lift Y))
#(define sw-trip-mark
   (sw-lifted (ly:stencil-add sw-pair-st sw-eq-st sw-trip-st)))
#(define sw-even-mark
   (sw-lifted (ly:stencil-add sw-pair-st sw-eq-st
                (ly:stencil-translate-axis sw-pair-st sw-shift X))))
swingText = \markup \with-dimensions #'(0 . 0) #'(0 . 0) \stencil #sw-even-mark
swingTripText = \markup \with-dimensions #'(0 . 0) #'(0 . 0) \stencil #sw-trip-mark

% ---- 練習番号: 見本の枠と文字の形をそのまま使う ----
\include "glyph_data3.ily"
#(define (reh-stencil grob)
   (let* ((txt (ly:grob-property grob 'text))
          (L (if (string? txt) txt (format #f "~a" txt)))
          (e (assoc L reh-letters))
          (hw (/ reh-box-w 2)) (hh (/ reh-box-h 2)) (t reh-box-t)
          (box (make-path-stencil
                 (list 'moveto (- hw) (- hh) 'lineto hw (- hh) 'lineto hw hh 'lineto (- hw) hh 'closepath
                       'moveto (+ (- hw) t) (+ (- hh) t) 'lineto (+ (- hw) t) (- hh t)
                       'lineto (- hw t) (- hh t) 'lineto (- hw t) (+ (- hh) t) 'closepath)
                 0 1 1 #t))
          (let-st (if e (make-path-stencil (cdr e) 0 1 1 #t) empty-stencil)))
     (ly:stencil-translate
       (ly:stencil-add box let-st)
       (cons hw hh))))

% ---- コード記号(原譜にあるパートだけ) ----
#(define-markup-command (chordSym layout props root acc qual ext) (string? string? string? string?)
   (let* ((parts (list (make-simple-markup root)))
          (parts (cond ((string=? acc "s") (append parts (list (make-raise-markup 0.5 (make-fontsize-markup -3 (make-sharp-markup))) (make-hspace-markup 0.35))))
                       ((string=? acc "f") (append parts (list (make-raise-markup 0.3 (make-fontsize-markup -3 (make-flat-markup))) (make-hspace-markup 0.35))))
                       (else parts)))
          (parts (if (string=? qual "") parts (append parts (list (make-simple-markup qual)))))
          (parts (if (string=? ext "") parts (append parts (list (make-raise-markup 0.6 (make-fontsize-markup -3 (make-simple-markup ext))))))))
     (interpret-markup layout props (make-fontsize-markup -1 (make-concat-markup parts)))))

\layout {
  \context {
    \Score
    \override TupletBracket.edge-height = #'(0.7 . 0.7)
    \override TupletBracket.thickness = #1.2
    \override BarNumber.font-shape = #'italic
    \override BarNumber.font-size = #-2
    \override BarNumber.break-visibility = #begin-of-line-visible
    barNumberVisibility = #(lambda (bn mp) (> bn 1))
    \override RehearsalMark.font-size = #2
    \override RehearsalMark.padding = #1.4
    \override RehearsalMark.font-series = #'bold
    \override RehearsalMark.stencil = #reh-stencil
    \override TupletNumber.font-series = #'bold
    \override TupletNumber.font-shape = #'italic
    \override TupletNumber.font-size = #-0.7
    \override TupletBracket.bracket-visibility = ##f
    \override MultiMeasureRest.expand-limit = #1
    \override MultiMeasureRest.thickness = #4
    \override MultiMeasureRest.hair-thickness = #1.6
    \override MultiMeasureRest.bound-padding = #1.2
    \override MultiMeasureRestNumber.font-series = #'bold
    \override MultiMeasureRestNumber.font-shape = #'italic
    \override MultiMeasureRestNumber.font-size = #2
    \override MultiMeasureRestNumber.padding = #0.6
    \autoBeamOff
  }
  \context {
    \Staff
    \override StaffSymbol.thickness = #1.3
  }
}

