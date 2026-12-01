import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:flutter_hbb/desktop/widgets/fa_support_client_surface.dart';
import 'package:flutter_hbb/desktop/widgets/fa_support_update_policy.dart';

void main() {
  Finder update() => find.ancestor(
      of: find.text('Atualizar'), matching: find.byWidgetPredicate((w) => w is TextButton));
  Widget app(FaSupportUpdateState state, VoidCallback? callback, Brightness brightness) =>
      MaterialApp(theme: ThemeData(brightness: brightness), home: Scaffold(body:
        FaSupportClientSurface(status: const Text('Teste'), access: const Text('ID'),
          warning: const SizedBox.shrink(), showInstall: true, onTechnical: () {},
          updateState: state, onUpdate: callback)));
  for (final brightness in Brightness.values) {
    testWidgets('verified update state changes button $brightness', (tester) async {
      await tester.binding.setSurfaceSize(const Size(800, 640));
      addTearDown(() => tester.binding.setSurfaceSize(null));
      var clicks = 0;
      void callback() => clicks++;
      for (final state in FaSupportUpdateState.values.where(
          (s) => s != FaSupportUpdateState.verifiedAvailable)) {
        await tester.pumpWidget(app(state, callback, brightness));
        await tester.pumpAndSettle();
        final b = tester.widget<TextButton>(update());
        expect(b.onPressed, isNull);
        await tester.tap(update());
        expect(clicks, 0);
      }
      await tester.pumpWidget(app(FaSupportUpdateState.verifiedAvailable, null, brightness));
      await tester.pumpAndSettle();
      expect(tester.widget<TextButton>(update()).onPressed, isNull);
      await tester.pumpWidget(app(FaSupportUpdateState.verifiedAvailable, callback, brightness));
      await tester.pumpAndSettle();
      final b = tester.widget<TextButton>(update());
      expect(b.onPressed, isNotNull);
      expect(b.style!.backgroundColor!.resolve({}), const Color(0xFF075EE1));
      expect(b.style!.foregroundColor!.resolve({}), Colors.white);
      await tester.tap(update());
      expect(clicks, 1);
      await tester.pumpWidget(app(FaSupportUpdateState.current, callback, brightness));
      await tester.pumpAndSettle();
      expect(tester.widget<TextButton>(update()).onPressed, isNull);
      expect(tester.takeException(), isNull);
    });
  }
}
