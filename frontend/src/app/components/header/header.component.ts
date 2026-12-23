import {
  AfterViewInit, ChangeDetectionStrategy, Component, ElementRef,
  OnDestroy, ViewChild, signal,
} from '@angular/core';
import { RADIO_CONFIG } from '../../core/config/radio.config';

interface Glyph {
  char: string;
  filter: string;
  transform: string;
}

@Component({
  selector: 'app-header',
  standalone: true,
  templateUrl: './header.component.html',
  changeDetection: ChangeDetectionStrategy.OnPush,
  host: {
    '(window:scroll)': 'onScroll()',
    '(window:resize)': 'onResize()',
    '(document:keydown.escape)': 'onEscape()',
  },
})
export class HeaderComponent implements AfterViewInit, OnDestroy {
  readonly scrolled = signal(false);
  readonly menuOpen = signal(false);
  readonly animating = signal(false);
  readonly social = RADIO_CONFIG.social;
  readonly nav = [
    { href: '#inicio', label: 'Inicio' },
    { href: '#programacion', label: 'Programación' },
    { href: '#capitulos', label: 'Capítulos' },
    { href: '#revistas', label: 'Revista' },
    { href: '#radioteca', label: 'Radioteca' },
    { href: '#live-sesion', label: 'Live session' },
  ];

  @ViewChild('menuToggle') private menuToggle!: ElementRef<HTMLButtonElement>;
  @ViewChild('logoText') private logoText!: ElementRef<HTMLElement>;

  private readonly original = Array.from(RADIO_CONFIG.name);
  readonly glyphs = signal<Glyph[]>(this.original.map(char => ({char, filter: '', transform: ''})));
  private observer?: IntersectionObserver;
  private animationFrame = 0;
  private scrollFrame = 0;
  private completed = false;

  ngAfterViewInit(): void {
    this.updateScrollState();
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    if ('IntersectionObserver' in window) {
      this.observer = new IntersectionObserver(entries => {
        if (entries.some(entry => entry.isIntersecting && entry.intersectionRatio >= 0.1)) {
          this.observer?.disconnect();
          this.playShuffle();
        }
      }, {threshold: 0.1});
      this.observer.observe(this.logoText.nativeElement);
    } else this.playShuffle();
  }

  onScroll(): void {
    if (this.scrollFrame) return;
    this.scrollFrame = requestAnimationFrame(() => {
      this.scrollFrame = 0;
      this.updateScrollState();
    });
  }

  private updateScrollState(): void {
    if (!this.scrolled() && window.scrollY > 60) this.scrolled.set(true);
    else if (this.scrolled() && window.scrollY < 20) {
      this.scrolled.set(false);
      this.closeMenu();
    }
  }

  onResize(): void {
    if (window.innerWidth >= 768) this.closeMenu();
  }

  toggleMenu(): void { this.menuOpen.update(value => !value); }
  closeMenu(): void { this.menuOpen.set(false); }
  onEscape(): void {
    if (!this.menuOpen()) return;
    this.closeMenu();
    this.menuToggle.nativeElement.focus();
  }

  replayShuffle(): void {
    if (this.completed) this.playShuffle();
  }

  private playShuffle(): void {
    if (this.animating() || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    this.animating.set(true);
    this.completed = false;
    const started = performance.now();
    const charset = '0123456789#%&*+=?';
    const frame = (now: number): void => {
      let letterIndex = 0;
      let settled = true;
      this.glyphs.set(this.original.map(char => {
        if (char === ' ') return { char, filter: '', transform: '' };
        const elapsed = now - started - letterIndex++ * 200;
        if (elapsed < 0) {
          settled = false;
          return { char, filter: '', transform: '' };
        }
        const progress = Math.min(1, elapsed / 300);
        if (progress < 1) settled = false;
        const eased = progress >= 1 ? 1 : (1 - 2 ** (-10 * progress)) / (1 - 2 ** -10);
        return {
          char: progress >= 1 || Math.floor(eased * 15) >= 14 ? char : charset[Math.floor(Math.random() * charset.length)],
          filter: progress >= 1 ? '' : 'blur(' + (Math.sin(progress * Math.PI) * 2.5).toFixed(2) + 'px)',
          transform: progress >= 1 ? '' : 'translateY(' + ((1 - eased) * .22).toFixed(3) + 'em)',
        };
      }));
      if (settled) {
        this.animating.set(false);
        this.completed = true;
        this.animationFrame = 0;
      } else this.animationFrame = requestAnimationFrame(frame);
    };
    this.animationFrame = requestAnimationFrame(frame);
  }

  ngOnDestroy(): void {
    this.observer?.disconnect();
    cancelAnimationFrame(this.animationFrame);
    cancelAnimationFrame(this.scrollFrame);
  }
}
