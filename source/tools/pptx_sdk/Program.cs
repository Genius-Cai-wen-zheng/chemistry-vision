using DocumentFormat.OpenXml;
using DocumentFormat.OpenXml.Packaging;
using DocumentFormat.OpenXml.Validation;
using DocumentFormat.OpenXml.Presentation;
using M3D=DocumentFormat.OpenXml.Office2019.Drawing.Model3D;
using M10=DocumentFormat.OpenXml.Office2010.PowerPoint;

const string am3d = "http://schemas.microsoft.com/office/drawing/2017/model3d";
IEnumerable<OpenXmlElement> Models(SlidePart slide) => slide.Slide.Descendants().Where(x=>x.LocalName=="model3d"&&x.NamespaceUri==am3d);
foreach(string file in args)
foreach (var requested in new[]{FileFormatVersions.Office2010,FileFormatVersions.Office2016,FileFormatVersions.Office2019, FileFormatVersions.Microsoft365,FileFormatVersions.None}) {
  var fmt = requested==FileFormatVersions.None?FileFormatVersions.Office2019:requested;
  var raw = requested==FileFormatVersions.None;
  var open = new OpenSettings {MarkupCompatibilityProcessSettings = new MarkupCompatibilityProcessSettings(raw?MarkupCompatibilityProcessMode.NoProcess:MarkupCompatibilityProcessMode.ProcessAllParts,fmt)};
  using var doc = PresentationDocument.Open(file, false, open);
  var slides = doc.PresentationPart!.SlideParts;
  var mods=slides.SelectMany(slide=>Models(slide)).ToList();
  var imgs=slides.Sum(slide=>slide.Slide.Descendants<Picture>().Count());
  var vids=slides.Sum(slide=>slide.Slide.Descendants<M10.Media>().Count());
  var svgs=slides.Sum(slide=>slide.Slide.Descendants().Where(x=>x.LocalName=="svgBlip").Count());
  var validator = new OpenXmlValidator(fmt);
  var errs = validator.Validate(doc).ToList();
  Console.WriteLine($"File={file} fmt={(raw?"Raw":fmt)} slides={slides.Count()} model3d={mods.Count} png={imgs} media={vids} svg={svgs} errors={errs.Count}");
  foreach(var grp in errs.GroupBy(err=>err.Id+err.Description)) {
    var err=grp.First();
    Console.WriteLine($"  {grp.Count()} * {err.Id} | {err.Description} | {err.Part?.Uri} | {err.Path?.XPath}");
  }
  foreach(var slide in slides)
    foreach(var m in Models(slide)){
      var model=new M3D.Model3D(m.OuterXml);
      var extra=validator.Validate(model).ToList();
      foreach(var err in extra) Console.WriteLine($"  3D {err.Id} {err.Description}");
      if(extra.Count>0) Environment.ExitCode=1;
      if(slide.GetPartById(model.Embed!.Value!) is not Model3DReferenceRelationshipPart glb) throw new Exception("Wrong 3D relationship type");
      var raster=model.GetFirstChild<M3D.Model3DRaster>()!;
      if(slide.GetPartById(raster.GetFirstChild<M3D.Blip>()!.Embed!.Value!) is not ImagePart png) throw new Exception("Missing image preview");
      if(glb.ContentType!="model/gltf-binary" || png.ContentType!="image/png") throw new Exception("Wrong model or raster MIME");
    }
  foreach(var slide in slides) {
    foreach(var media in slide.Slide.Descendants<M10.Media>()){
      var rel=slide.DataPartReferenceRelationships.Single(r=>r.Id==media.Embed!.Value);
      if(rel is not MediaReferenceRelationship || rel.DataPart.ContentType!="video/mp4")
        throw new Exception("Missing or incorrect MP4 media part");
      if(!slide.DataPartReferenceRelationships.Any(r=>r is VideoReferenceRelationship && r.DataPart.Uri==rel.DataPart.Uri))
        throw new Exception("Missing video reference");
    }
    foreach(var item in slide.Slide.Descendants().Where(x=>x.LocalName=="svgBlip")){
      var id=item.GetAttributes().Single(attr=>attr.LocalName=="embed").Value!;
      if(slide.GetPartById(id) is not ImagePart svg || svg.ContentType!="image/svg+xml")
        throw new Exception("Wrong SVG part");
    }
  }
  if(errs.Count!=0) Environment.ExitCode=1;
}
