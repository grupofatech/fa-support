import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:flutter_hbb/desktop/widgets/fa_support_access.dart';

void main() {
  for (final brightness in Brightness.values) {
    for (final width in [300.0, 460.0]) {
      testWidgets('copy is centered and copies live ID: $brightness $width',
          (tester) async {
        final controller = TextEditingController(text: '123 456 789');
        addTearDown(controller.dispose);
        String? copied;
        final messenger =
            TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger;
        messenger.setMockMethodCallHandler(SystemChannels.platform, (call) async {
          if (call.method == 'Clipboard.setData') {
            copied = (call.arguments as Map)['text'] as String;
          }
          return null;
        });
        addTearDown(() => messenger.setMockMethodCallHandler(
            SystemChannels.platform, null));
        await tester.pumpWidget(MaterialApp(
          theme: ThemeData(brightness: brightness),
          home: Scaffold(body: Center(child: SizedBox(
            width: width,
            child: FaSupportAccessCard(id: controller),
          ))),
        ));
        await tester.pumpAndSettle();
        final square = find.byKey(const ValueKey('fa-support-copy-square'));
        final icon = find.byIcon(Icons.copy_outlined);
        final center = tester.getCenter(square);
        final iconCenter = tester.getCenter(icon);
        expect(tester.getSize(square), const Size(48, 48));
        expect(iconCenter.dx, closeTo(center.dx, 0.1));
        expect(iconCenter.dy, closeTo(center.dy, 0.1));
        await tester.tap(icon);
        await tester.pumpAndSettle();
        expect(copied, '123 456 789');
        controller.text = '';
        await tester.pumpAndSettle();
        expect(tester.widget<IconButton>(find.byType(IconButton)).onPressed, isNull);
        expect(tester.takeException(), isNull);
      });
    }
  }
}
