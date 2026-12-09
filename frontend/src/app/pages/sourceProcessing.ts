export interface SourceProcessingInput {
  status: string;
  indexingStep: string | null;
  processingStage?: string;
  indexingProgress: number;
  processingDelayed: boolean;
  processorAvailable: boolean;
}

export interface SourceProcessingDescription {
  label: string;
  warning: string | undefined;
  warningCode: "REINDEX_FAILED" | "DOCUMENT_PROCESSOR_UNAVAILABLE" | "DOCUMENT_PROCESSING_DELAYED" | undefined;
}

export function shouldShowReindexAction(source: {
  status: string;
  indexingStep: string | null;
  indexedAt?: string | null;
  mathExtractionStatus?: string;
}): boolean {
  return source.status === "FAILED"
    || source.indexingStep === "REINDEX_FAILED"
    || (source.status === "READY" && (
      !source.indexedAt
      || source.mathExtractionStatus === "PARTIAL"
      || source.mathExtractionStatus === "FAILED"
    ));
}

export function describeSourceProcessing(
  source: SourceProcessingInput,
): SourceProcessingDescription {
  const processing = !["READY", "FAILED", "DELETED"].includes(source.status);
  const stage = source.processingStage ?? source.indexingStep ?? source.status;
  if (stage === "REINDEX_FAILED" && source.status === "READY") {
    return {
      label: "Sẵn sàng với chỉ mục trước đó",
      warningCode: "REINDEX_FAILED",
      warning: "Lập chỉ mục lại thất bại; phiên bản trước vẫn có thể sử dụng.",
    };
  }
  const warningCode = processing
    ? !source.processorAvailable
      ? "DOCUMENT_PROCESSOR_UNAVAILABLE"
      : source.processingDelayed
        ? "DOCUMENT_PROCESSING_DELAYED"
        : undefined
    : undefined;
  const warning = warningCode === "DOCUMENT_PROCESSOR_UNAVAILABLE"
    ? "Bộ xử lý tài liệu chưa hoạt động. Tài liệu đã được lưu."
    : warningCode === "DOCUMENT_PROCESSING_DELAYED"
      ? "Tài liệu đang chờ hoặc xử lý lâu hơn dự kiến. Bạn không cần tải lại tệp."
      : undefined;
  if (processing && stage === "QUEUED" && source.status !== "UPLOADED") {
    return { label: "Đã tải lên, đang chờ bộ xử lý RAG", warning, warningCode };
  }
  if (source.status === "UPLOADED" || (processing && source.indexingStep === "QUEUED")) {
    return { label: "Đã tải lên, đang chờ bộ xử lý", warning, warningCode };
  }
  const labels: Record<string, string> = {
    REINDEX_QUEUED: "Đang xử lý lại tài liệu",
    UPLOADING_TO_RAG: "Đang chuyển tài liệu sang dịch vụ phân tích",
    VALIDATING: "Đang kiểm tra tệp",
    PARSING: "Đang đọc nội dung tài liệu",
    CHUNKING: "Đang chia tài liệu thành các đoạn",
    EMBEDDING: "Đang tạo chỉ mục tìm kiếm",
    SYNCING: "Đang đồng bộ kết quả",
    READY: "Sẵn sàng để sinh quiz",
    FAILED: "Xử lý tài liệu thất bại",
  };
  return { label: labels[stage] ?? labels[source.status] ?? "Đang xử lý tài liệu", warning, warningCode };
}
