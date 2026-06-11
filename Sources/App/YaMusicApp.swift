import SwiftUI

@main
struct YaMusicApp: App {
    var body: some Scene {
        WindowGroup {
            RootView()
                .frame(minWidth: 420, minHeight: 320)
        }
        .windowResizability(.contentMinSize)
    }
}
