import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:flutter_hbb/desktop/widgets/fa_support_client_surface.dart';
import 'package:flutter_hbb/desktop/widgets/fa_support_access.dart';

void main() {
  for (final brightness in Brightness.values) {
    testWidgets('alignment and header controls $brightness', (tester) async {
      await tester.binding.setSurfaceSize(const Size(800, 640));
      addTearDown(() => tester.binding.setSurfaceSize(null));
      final id = TextEditingController(text: '123 456 789');
      addTearDown(id.dispose);
      var installs = 0;
      await tester.pumpWidget(MaterialApp(
        theme: ThemeData(brightness: brightness),
        home: Scaffold(
            body: FaSupportClientSurface(
          status: const Text('Estado de teste'),
          access: FaSupportAccessCard(id: id),
          warning: const SizedBox.shrink(),
          showInstall: true,
          onTechnical: () {},
          onInstall: () => installs++,
        )),
      ));
      await tester.pumpAndSettle();
      expect(tester.getCenter(find.byIcon(Icons.monitor_outlined)).dy,
          closeTo(tester.getCenter(find.text('Seu ID de acesso')).dy, 1));
      final notice = find.byKey(const ValueKey('fa-support-security-notice'));
      expect(tester.getCenter(notice).dx, closeTo(400, 1));
      final art = find.byKey(const ValueKey('fa-support-desk-art'));
      expect(art, findsOneWidget);
      expect(tester.getCenter(art).dx,
          greaterThan(tester.getCenter(find.text('Seu ID de acesso')).dx));
      expect(tester.getCenter(find.text('Atualizar')).dy,
          closeTo(tester.getCenter(find.text('Instalar')).dy, 1));
      expect(tester.getCenter(find.text('Solicitar atendimento')).dy,
          closeTo(tester.getCenter(find.text('Agendar pelo WhatsApp')).dy, 1));
      expect(tester.getCenter(find.text('Solicitar atendimento')).dx,
          lessThan(tester.getCenter(find.text('Agendar pelo WhatsApp')).dx));
      expect(
          tester.getCenter(find.byIcon(Icons.verified_user_outlined)).dy,
          closeTo(
              tester
                  .getCenter(find.text(
                      'Confira a solicitação antes de autorizar o acesso remoto.'))
                  .dy,
              1));
      Finder link(String label) => find.ancestor(
          of: find.text(label),
          matching: find.byWidgetPredicate((w) => w is TextButton));
      final install = tester.widget<TextButton>(link('Instalar'));
      final update = tester.widget<TextButton>(link('Atualizar'));
      expect(install.onPressed, isNotNull);
      expect(update.onPressed, isNull);
      for (final button in [install, update]) {
        final style = button.style!;
        expect(style.backgroundColor!.resolve({}), isNot(Colors.transparent));
        expect(style.backgroundColor!.resolve({WidgetState.disabled}),
            isNot(Colors.transparent));
        expect(style.side!.resolve({}), isNot(BorderSide.none));
        expect(style.foregroundColor!.resolve({}),
            isNot(style.foregroundColor!.resolve({WidgetState.disabled})));
      }
      await tester.ensureVisible(find.text('Instalar'));
      await tester.tap(find.text('Instalar'));
      expect(installs, 1);
      expect(tester.takeException(), isNull);
    });
  }
}
