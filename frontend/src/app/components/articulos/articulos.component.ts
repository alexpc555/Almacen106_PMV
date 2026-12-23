import { ChangeDetectionStrategy, Component, ElementRef, OnDestroy, ViewChild, computed, inject, signal } from '@angular/core';
import { ContenidoService } from '../../core/services/contenido.service';
import { ArticuloApi } from '../../models/contenido';

@Component({selector:'app-articulos',standalone:true,templateUrl:'./articulos.component.html',changeDetection:ChangeDetectionStrategy.OnPush})
export class ArticulosComponent implements OnDestroy {
  readonly data = inject(ContenidoService);
  readonly articles = computed(() => this.data.articulos().filter(a => a.revista_id === null));
  readonly selected = signal<ArticuloApi | null>(null);
  @ViewChild('dialog') private dialog!: ElementRef<HTMLDialogElement>;
  private returnFocus: HTMLElement | null = null;

  open(article: ArticuloApi, event: Event): void {
    event.preventDefault(); this.returnFocus = event.currentTarget as HTMLElement;
    this.selected.set(article); this.dialog.nativeElement.showModal(); document.body.classList.add('article-modal-open');
  }
  close(): void { if (this.dialog.nativeElement.open) this.dialog.nativeElement.close(); }
  onBackdrop(event: MouseEvent): void { if (event.target === this.dialog.nativeElement) this.close(); }
  onClosed(): void { this.selected.set(null); document.body.classList.remove('article-modal-open'); this.returnFocus?.focus(); this.returnFocus=null; }
  ngOnDestroy(): void { document.body.classList.remove('article-modal-open'); }
}
