import { ChangeDetectionStrategy, Component, computed, inject, signal } from '@angular/core';
import { ContenidoService } from '../../core/services/contenido.service';
import { RADIO_CONFIG } from '../../core/config/radio.config';

@Component({selector:'app-programacion',standalone:true,templateUrl:'./programacion.component.html',changeDetection:ChangeDetectionStrategy.OnPush})
export class ProgramacionComponent {
  readonly data = inject(ContenidoService);
  readonly days = ['Lunes','Martes','Miércoles','Jueves','Viernes','Sábado','Domingo'];
  readonly now = new Intl.DateTimeFormat('en-CA',{timeZone:RADIO_CONFIG.timezone,year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(new Date());
  readonly today = Object.fromEntries(this.now.map(x=>[x.type,x.value]));
  readonly month = signal({year:Number(this.today['year']),month:Number(this.today['month'])-1});
  readonly title = computed(() => new Intl.DateTimeFormat('es-MX',{month:'long',year:'numeric',timeZone:'UTC'}).format(new Date(Date.UTC(this.month().year,this.month().month,1))));
  readonly dates = computed(() => {
    const {year,month}=this.month();
    const count=new Date(Date.UTC(year,month+1,0)).getUTCDate();
    const offset=(new Date(Date.UTC(year,month,1)).getUTCDay()+6)%7;
    return Array.from({length:offset+count},(_,i)=>{
      if(i<offset) return null;
      const day=i-offset+1, weekday=new Date(Date.UTC(year,month,day)).getUTCDay();
      const key=year+'-'+String(month+1).padStart(2,'0')+'-'+String(day).padStart(2,'0');
      const episodes=this.data.capitulos().filter(e=>e.fecha_emision===key);
      return {day, planned:weekday===2||weekday===4, edition:day===count, episodes};
    });
  });
  move(delta:number): void { const date=new Date(Date.UTC(this.month().year,this.month().month+delta,1)); this.month.set({year:date.getUTCFullYear(),month:date.getUTCMonth()}); }
}
