import SwiftUI

struct RootView: View {
    var body: some View {
        VStack(spacing: 12) {
            Image(systemName: "waveform")
                .font(.system(size: 48))
                .foregroundStyle(.tint)
            Text("YaMusic Lite")
                .font(.title2.weight(.semibold))
            Text("Phase 0 — skeleton")
                .foregroundStyle(.secondary)
        }
        .padding(40)
    }
}
