import { AfterViewInit, ChangeDetectionStrategy, Component, ElementRef, OnDestroy, ViewChild, inject, signal } from '@angular/core';
import { AudioService } from '../../core/services/audio.service';
@Component({selector:'app-player',standalone:true,templateUrl:'./player.component.html',changeDetection:ChangeDetectionStrategy.OnPush})
export class PlayerComponent implements AfterViewInit, OnDestroy {
  readonly audio = inject(AudioService);
  readonly mini = signal(false);
  @ViewChild('mainPlayer') private mainPlayer!: ElementRef<HTMLElement>;
  private observer?: IntersectionObserver;
  ngAfterViewInit(): void {
    if ('IntersectionObserver' in window) {
      this.observer = new IntersectionObserver(([entry])=>this.mini.set(!entry.isIntersecting), {threshold:0});
      this.observer.observe(this.mainPlayer.nativeElement);
    }
  }
  formatTime(seconds:number):string { const value=Math.max(0,Math.floor(seconds));return Math.floor(value/60)+':'+String(value%60).padStart(2,'0'); }
  onSeek(event:Event):void {this.audio.seek((event.target as HTMLInputElement).valueAsNumber);}
  onVolumeChange(event:Event):void {this.audio.setVolume((event.target as HTMLInputElement).valueAsNumber);}
  ngOnDestroy():void {this.observer?.disconnect();}
}
