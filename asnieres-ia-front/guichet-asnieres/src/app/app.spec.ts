import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { App } from './app';

describe('App', () => {
  const chatUrl = 'http://127.0.0.1:8000/chat';
  const loadingText = 'Recherche dans les informations municipales...';

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [App],
      providers: [provideHttpClient(), provideHttpClientTesting()],
    }).compileComponents();
  });

  afterEach(() => TestBed.inject(HttpTestingController).verify());

  it('should create the app', () => {
    const fixture = TestBed.createComponent(App);
    const app = fixture.componentInstance;
    expect(app).toBeTruthy();
  });

  it('should render the welcome prompt before the conversation starts', async () => {
    const fixture = TestBed.createComponent(App);
    fixture.detectChanges();
    await fixture.whenStable();
    const compiled = fixture.nativeElement as HTMLElement;
    expect(compiled.querySelector('h2')?.textContent).toContain('Comment la Mairie d\'Asnières peut-elle vous aider ?');
  });

  it('should show the question and loading indicator, then replace the indicator with the answer', () => {
    const fixture = TestBed.createComponent(App);
    const app = fixture.componentInstance;
    app.handlePrompt('Quels sont les horaires de la mairie ?');
    fixture.detectChanges();

    const compiled = fixture.nativeElement as HTMLElement;
    expect(compiled.textContent).toContain('Quels sont les horaires de la mairie ?');
    expect(compiled.textContent).toContain(loadingText);

    const http = TestBed.inject(HttpTestingController);
    const request = http.expectOne({ method: 'POST', url: chatUrl });
    const textarea = compiled.querySelector('textarea')!;
    const send = compiled.querySelector<HTMLButtonElement>('app-chat-input button:last-child')!;
    textarea.value = 'Une deuxième question';
    textarea.dispatchEvent(new Event('input'));
    fixture.detectChanges();
    expect(send.disabled).toBe(true);
    send.click();
    send.click();
    textarea.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter' }));
    textarea.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter' }));
    app.handlePrompt('Un autre envoi');
    http.expectNone(chatUrl);
    expect(app.messages().filter((message) => message.role === 'user')).toHaveLength(1);

    request.flush({ answer: 'Voici les horaires.', sources: [] });
    fixture.detectChanges();
    expect(compiled.textContent).toContain('Voici les horaires.');
    expect(compiled.textContent).not.toContain(loadingText);
    expect(send.disabled).toBe(false);
  });

  it('should remove the loading indicator and allow a retry after an error', () => {
    const fixture = TestBed.createComponent(App);
    fixture.componentInstance.handlePrompt('Quels sont les horaires de la mairie ?');
    const http = TestBed.inject(HttpTestingController);
    http.expectOne(chatUrl).flush(null, { status: 503, statusText: 'Service Unavailable' });
    fixture.detectChanges();
    expect(fixture.nativeElement.textContent).toContain('Impossible de contacter le serveur.');
    expect(fixture.nativeElement.textContent).not.toContain(loadingText);
    expect(fixture.componentInstance.sending()).toBe(false);
  });

  it('should return to the home page from a conversation', async () => {
    const fixture = TestBed.createComponent(App);
    const app = fixture.componentInstance;
    app.handlePrompt('Quels sont les horaires de la mairie ?');
    fixture.detectChanges();

    app.returnToHome();
    TestBed.inject(HttpTestingController).expectOne(chatUrl).flush({ answer: 'Ancienne réponse', sources: [] });
    fixture.detectChanges();
    await fixture.whenStable();

    const compiled = fixture.nativeElement as HTMLElement;
    expect(compiled.querySelector('h2')?.textContent).toContain('Comment la Mairie d\'Asnières peut-elle vous aider ?');
    expect(compiled.textContent).not.toContain('Quels sont les horaires de la mairie ?');
    expect(compiled.textContent).not.toContain('Ancienne réponse');
  });
});
