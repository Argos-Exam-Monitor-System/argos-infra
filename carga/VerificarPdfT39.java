package br.edu.argos.report;

import java.lang.reflect.InvocationTargetException;
import java.nio.file.Path;
import java.util.List;
import org.apache.pdfbox.Loader;
import org.apache.pdfbox.pdmodel.PDDocument;
import org.apache.pdfbox.text.PDFTextStripper;

/** Executa no classpath de testes do Report fixado na SPEC-019. */
public final class VerificarPdfT39 {
  private VerificarPdfT39() {}

  public static void main(String[] args) throws Exception {
    if (args.length == 0) {
      throw new IllegalArgumentException("Informe o caminho de pelo menos um PDF geral baixado");
    }
    var root = Mass50Fixture.ROOT;
    var manifest =
        Mass50Fixture.JSON.readValue(
            root.resolve("manifest.json").toFile(), Mass50Fixture.Manifest.class);
    var participants =
        Mass50Fixture.JSON
            .readTree(root.resolve("session-report-data.json").toFile())
            .get("participants");
    var verifyImages =
        Mass50ReportTest.class.getDeclaredMethod(
            "verifyImages", PDDocument.class, List.class, boolean.class);
    verifyImages.setAccessible(true);
    if (participants.size() != 50 || manifest.evidence().size() != 80) {
      throw new IllegalStateException("O classpath deve apontar para a massa T48 de 50 participantes");
    }
    for (String pdf : args) {
      try (var document = Loader.loadPDF(Path.of(pdf).toFile())) {
        String text = new PDFTextStripper().getText(document);
        for (var participant : participants) {
          if (!text.contains(participant.get("name").asText())
              || !text.contains(participant.get("registration").asText())) {
            throw new IllegalStateException("PDF geral sem participante esperado: " + pdf);
          }
        }
        try {
          verifyImages.invoke(null, document, manifest.evidence(), true);
        } catch (InvocationTargetException failure) {
          throw new IllegalStateException("Capturas divergentes no PDF: " + pdf, failure.getCause());
        }
        System.out.printf(
            "PDF válido: 50 participantes, 80 capturas, %d páginas%n", document.getNumberOfPages());
      }
    }
  }
}
