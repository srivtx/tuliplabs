// lift <in> <out.png> : Apple Vision subject lift (the cut-out macOS Photos uses), all instances, cropped. Build: swiftc -O tools/lift.swift -o /tmp/lift
import Foundation; import Vision; import CoreImage; import AppKit
let a = CommandLine.arguments; let url = URL(fileURLWithPath: a[1]); let out = URL(fileURLWithPath: a[2])
guard let ci = CIImage(contentsOf: url) else { print("bad image"); exit(1) }
let h = VNImageRequestHandler(ciImage: ci); let r = VNGenerateForegroundInstanceMaskRequest()
do { try h.perform([r]) } catch { print("fail", error); exit(1) }
guard let res = r.results?.first else { print("no subject"); exit(2) }
let pb = try res.generateMaskedImage(ofInstances: res.allInstances, from: h, croppedToInstancesExtent: true)
let img = CIImage(cvPixelBuffer: pb); let ctx = CIContext()
try ctx.writePNGRepresentation(of: img, to: out, format: .RGBA8, colorSpace: CGColorSpace(name: CGColorSpace.sRGB)!)
print("ok", Int(img.extent.width), Int(img.extent.height), res.allInstances.count)
