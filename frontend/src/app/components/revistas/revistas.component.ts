import { ChangeDetectionStrategy, Component, inject } from '@angular/core';
import { ContenidoService } from '../../core/services/contenido.service';
@Component({selector:'app-revistas',standalone:true,templateUrl:'./revistas.component.html',changeDetection:ChangeDetectionStrategy.OnPush})
export class RevistasComponent {
  readonly data = inject(ContenidoService);
  month(m: number, y: number): string { return new Intl.DateTimeFormat('es-MX',{month:'long',year:'numeric',timeZone:'UTC'}).format(new Date(Date.UTC(y,m-1,1))); }
}
