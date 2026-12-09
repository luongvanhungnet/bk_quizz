import { describe, expect, it } from "vitest";
import { cognitiveDistribution, cognitiveLabel } from "./cognitive";

describe("cognitive levels", () => {
  it("distributes forty balanced questions using the canonical weights", () => {
    expect(cognitiveDistribution(40)).toEqual({
      L1: 4,
      L2: 10,
      L3: 14,
      L4: 10,
      L5: 2,
    });
    expect(cognitiveLabel("BALANCED")).toBe("Cân bằng");
  });

  it("assigns the last question to L2 when L2 and L4 tie", () => {
    expect(cognitiveDistribution(2)).toEqual({
      L1: 0,
      L2: 1,
      L3: 1,
      L4: 0,
      L5: 0,
    });
  });
});
