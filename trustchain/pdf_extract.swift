import Foundation
import PDFKit

guard CommandLine.arguments.count == 2,
      let document = PDFDocument(url: URL(fileURLWithPath: CommandLine.arguments[1])),
      document.pageCount > 0 else {
    fputs("Cannot read PDF\n", stderr)
    exit(1)
}

let pages = (0..<document.pageCount).map { index in
    ["page": index + 1, "text": document.page(at: index)?.string ?? ""] as [String : Any]
}
let data = try JSONSerialization.data(withJSONObject: pages)
FileHandle.standardOutput.write(data)
