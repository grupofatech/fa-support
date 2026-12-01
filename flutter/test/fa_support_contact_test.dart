import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:flutter_hbb/desktop/widgets/fa_support_contact.dart';

void main() {
  test('institutional WhatsApp, separate encoded message types', () {
    final request = faSupportContactUri(
        FaSupportContactKind.request, '123 456 789', 'Áudio & vídeo');
    final schedule = faSupportContactUri(
        FaSupportContactKind.schedule, '123 456 789', 'Terça 14h');
    expect(request.scheme, 'https');
    expect(request.host, 'wa.me');
    expect(request.path, '/5564992608307');
    expect(request.queryParameters['text'],
        contains('solicitar atendimento remoto'));
    expect(request.queryParameters['text'], contains('123 456 789'));
    expect(request.queryParameters['text'], contains('Áudio & vídeo'));
    expect(schedule.queryParameters['text'],
        contains('agendar um atendimento remoto'));
    expect(schedule.queryParameters['text'], contains('Terça 14h'));
    expect(
        faSupportContactUri(FaSupportContactKind.request, 'loading', '')
            .queryParameters['text'],
        isNot(contains('loading')));
  });
  for (final kind in FaSupportContactKind.values) {
    testWidgets('opens review without launching externally: $kind',
        (tester) async {
      await tester.pumpWidget(MaterialApp(
          home: Scaffold(
              body: Builder(
        builder: (context) => TextButton(
          onPressed: () => showFaSupportContact(context, kind, '123 456 789'),
          child: const Text('Abrir teste'),
        ),
      ))));
      await tester.tap(find.text('Abrir teste'));
      await tester.pumpAndSettle();
      expect(
          find.text(kind == FaSupportContactKind.schedule
              ? 'Agendar atendimento'
              : 'Solicitar atendimento'),
          findsOneWidget);
      expect(find.text('Abrir WhatsApp'), findsOneWidget);
      expect(find.text('Copiar mensagem'), findsOneWidget);
      expect(find.textContaining('ID do F A Support: 123 456 789'),
          findsOneWidget);
      await tester.tap(find.text('Fechar'));
      await tester.pumpAndSettle();
      expect(find.text('Abrir WhatsApp'), findsNothing);
    });
  }
}
