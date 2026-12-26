\version "2.24.3"
% 見本(平成キッズコーナー)の画像から取り出した記号形状に差し替える
\include "glyph_data.ily"

#(define (path-stencil p) (make-path-stencil p 0 1 1 #t))
#(define st-head   (path-stencil p-head))
#(define st-qrest  (path-stencil p-qrest))
#(define st-erest  (path-stencil p-erest))
#(define st-sharp  (path-stencil p-sharp))
#(define st-natural (path-stencil p-natural))
#(define st-clef   (path-stencil p-clef))

#(define st-half (path-stencil (append p-half-outer p-half-hole)))
#(define (cg-notehead grob)
   (let ((log (ly:grob-property grob 'duration-log)))
     (cond ((>= log 2) st-head)
           ((= log 1) st-half)
           (else (ly:note-head::print grob)))))

#(define (cg-rest grob)
   (let ((log (ly:grob-property grob 'duration-log)))
     (cond ((= log 2) st-qrest)
           ((= log 3) st-erest)
           (else (ly:rest::print grob)))))

#(define (cg-accidental grob)
   (let ((alt (ly:grob-property grob 'alteration)))
     (cond ((= alt 1/2) st-sharp)
           ((= alt 0) st-natural)
           (else (ly:accidental-interface::print grob)))))

#(define (cg-clef grob)
   (if (equal? (ly:grob-property grob 'glyph-name) "clefs.G")
       st-clef
       (ly:clef::print grob)))

% 調号(♯のみ・ト音記号用の標準配置)
#(define sharp-positions '(4 1 5 2 -1 3 0))
#(define (cg-keysig grob)
   (let* ((alist (ly:grob-property grob 'alteration-alist))
          (n (length alist))
          (adv 1.13))
     (if (and (> n 0) (every (lambda (p) (= (cdr p) 1/2)) alist))
         (let loop ((i 0) (acc empty-stencil))
           (if (= i n)
               acc
               (loop (1+ i)
                     (ly:stencil-add
                      acc
                      (ly:stencil-translate st-sharp
                        (cons (+ (* i adv) (/ sharp-width 2))
                              (* 0.5 (list-ref sharp-positions i))))))))
         (ly:key-signature-interface::print grob))))

#(define st-flag-d (path-stencil p-flag-d))
#(define st-flag-u (path-stencil p-flag-u))
#(define (cg-flag grob)
   (let* ((stem (ly:grob-parent grob X))
          (log (ly:grob-property stem 'duration-log))
          (dir (ly:grob-property stem 'direction))
          (n (- log 2))
          (base (if (= dir 1) st-flag-u st-flag-d))
          (step (if (= dir 1) -0.75 0.75)))
     (let loop ((i 0) (acc empty-stencil))
       (if (>= i n)
           acc
           (loop (1+ i)
                 (ly:stencil-add acc (ly:stencil-translate-axis base (* i step) Y)))))))

#(define dyn-table
   `(("f" . ,p-dyn-f) ("p" . ,p-dyn-p) ("mp" . ,p-dyn-mp)
     ("mf" . ,p-dyn-mf) ("ff" . ,p-dyn-ff)))
#(define (cg-dynamic grob)
   (let* ((txt (ly:grob-property grob 'text))
          (e (and (string? txt) (assoc txt dyn-table))))
     (if e
         (let ((s (path-stencil (cdr e))))
           s)
         (ly:text-interface::print grob))))

customGlyphs = \layout {
  \context {
    \Score
    \override Clef.stencil = #cg-clef
    \override KeySignature.stencil = #cg-keysig
    \override Accidental.stencil = #cg-accidental
    \override DynamicText.stencil = #cg-dynamic
  }
  \context {
    \Staff
    \override NoteHead.stencil = #cg-notehead
    \override Flag.stencil = #cg-flag
    \override NoteHead.stem-attachment = #(lambda (grob) (cons (* 0.9 (ly:grob-property (ly:grob-object grob 'stem) 'direction)) 0))
    \override Rest.stencil = #cg-rest
  }
}
