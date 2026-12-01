import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:flutter_hbb/desktop/widgets/fa_support_client_surface.dart';
import 'package:flutter_hbb/desktop/widgets/fa_support_access.dart';
import 'package:flutter_hbb/desktop/widgets/fa_support_update_policy.dart';

void main() {
  for (final brightness in Brightness.values) {
    for (final width in [360.0, 800.0]) {
      for (final scale in [1.0, 1.5]) {
        testWidgets('client $brightness $width $scale', (tester) async {
          await tester.binding.setSurfaceSize(Size(width, 600));
          addTearDown(() => tester.binding.setSurfaceSize(null));
          final id = TextEditingController(text: '123 456 789');
          addTearDown(id.dispose);
          await tester.pumpWidget(MaterialApp(
            theme: ThemeData(brightness: brightness),
            home: MediaQuery(
              data: MediaQueryData(
                  size: Size(width, 600), textScaler: TextScaler.linear(scale)),
              child: Scaffold(
                  body: FaSupportClientSurface(
                status: const Text('Estado de teste'),
                access: FaSupportAccessCard(id: id),
                warning: const SizedBox.shrink(),
                showInstall: true,
                onTechnical: () {},
              )),
            ),
          ));
          await tester.pumpAndSettle();
          expect(find.text('F A Support'), findsOneWidget);
          expect(find.text('123 456 789'), findsOneWidget);
          expect(find.text('Solicitar atendimento'), findsOneWidget);
          expect(find.text('Agendar pelo WhatsApp'), findsOneWidget);
          expect(find.text('Instalar'), findsOneWidget);
          expect(find.text('Atualizar'), findsOneWidget);
          expect(
              find
                  .ancestor(
                      of: find.text('Solicitar atendimento'),
                      matching:
                          find.byWidgetPredicate((w) => w is FilledButton))
                  .evaluate()
                  .single
                  .widget is FilledButton,
              isTrue);
          expect(
              (tester.widget(find.ancestor(
                          of: find.text('Solicitar atendimento'),
                          matching:
                              find.byWidgetPredicate((w) => w is FilledButton)))
                      as FilledButton)
                  .onPressed,
              isNull);
          expect(tester.takeException(), isNull);
        });
      }
    }
  }
  testWidgets('installed mode omits install; real callbacks only',
      (tester) async {
    var updates = 0;
    await tester.pumpWidget(MaterialApp(
        home: Scaffold(
      body: FaSupportClientSurface(
        status: const Text('Teste'),
        access: const Text('ID'),
        warning: const SizedBox.shrink(),
        showInstall: false,
        onTechnical: () {},
        updateState: FaSupportUpdateState.verifiedAvailable,
        onUpdate: () => updates++,
      ),
    )));
    await tester.pumpAndSettle();
    expect(find.text('Instalar'), findsNothing);
    await tester.ensureVisible(find.text('Atualizar'));
    await tester.tap(find.text('Atualizar'));
    expect(updates, 1);
    expect(tester.takeException(), isNull);
  });
}
