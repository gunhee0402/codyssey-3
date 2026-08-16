import json
import time

EPSILON = 1e-9


# ==========================================
# 1. 2D & 1D Pattern / Filter Data Structure
# ==========================================
class Pattern2D:

    def __init__(self, size: int, data: list = None):
        self.size = size
        if data:
            self.data = data
        else:
            self.data = [[0.0] * size for _ in range(size)]

    def get_value(self, r: int, c: int) -> float:
        return self.data[r][c]

    def set_value(self, r: int, c: int, val: float):
        self.data[r][c] = val

    def to_1d(self) -> list:
        
        flat = []
        for row in self.data:
            flat.extend(row)
        return flat

    def display(self):
        
        for row in self.data:
            print(" ".join(f"{int(v)}" if v.is_integer() else f"{v}" for v in row))


# ==========================================
# 2. MAC 연산 및 최적화 연산
# ==========================================
def mac_operation_2d(pattern: Pattern2D, filter_pattern: Pattern2D) -> float:
    
    score = 0.0
    n = pattern.size
    for r in range(n):
        for c in range(n):
            score += pattern.get_value(r, c) * filter_pattern.get_value(r, c)
    return score


def mac_operation_1d(
    pattern_1d: list, filter_1d: list, total_elements: int
) -> float:
    
    score = 0.0
    for i in range(total_elements):
        score += pattern_1d[i] * filter_1d[i]
    return score


def measure_mac_time(
    pattern: Pattern2D, filter_pattern: Pattern2D, iterations: int = 10
) -> tuple:
    
    score = mac_operation_2d(pattern, filter_pattern)

    start_time = time.perf_counter()
    for _ in range(iterations):
        _ = mac_operation_2d(pattern, filter_pattern)
    end_time = time.perf_counter()

    avg_time_ms = ((end_time - start_time) / iterations) * 1000.0
    return score, avg_time_ms


# ==========================================
# 3. 보너스 과제 2: 패턴 생성기
# ==========================================
class PatternGenerator:
    

    @staticmethod
    def generate_cross(size: int) -> Pattern2D:
        p = Pattern2D(size)
        mid = size // 2
        for i in range(size):
            p.set_value(mid, i, 1.0)
            p.set_value(i, mid, 1.0)
        return p

    @staticmethod
    def generate_x(size: int) -> Pattern2D:
        p = Pattern2D(size)
        for i in range(size):
            p.set_value(i, i, 1.0)
            p.set_value(i, size - 1 - i, 1.0)
        return p


# ==========================================
# 4. 라벨 정규화 및 점수 판정 정책
# ==========================================
def normalize_label(label: str) -> str:
    if label is None:
        return "UNKNOWN"
    lbl = str(label).strip().lower()
    if lbl in ["cross", "+"]:
        return "Cross"
    elif lbl in ["x"]:
        return "X"
    return str(label)


def evaluate_scores(score_a: float, score_b: float) -> str:
    diff = abs(score_a - score_b)
    if diff < EPSILON:
        return "UNDECIDED"
    elif score_a > score_b:
        return "Cross"
    else:
        return "X"


# ==========================================
# 5. 모드 1: 사용자 입력 (3x3)
# ==========================================
def get_3x3_input(prompt_name: str) -> Pattern2D:
    print(f"\n{prompt_name} (3줄 입력, 공백 구분):")
    while True:
        rows = []
        valid = True
        for i in range(3):
            line = input().strip()
            tokens = line.split()
            if len(tokens) != 3:
                print(
                    "입력 형식 오류: 각 줄에 3개의 숫자를 공백으로 구분해 입력하세요."
                )
                valid = False
                break
            try:
                row_vals = [float(x) for x in tokens]
                rows.append(row_vals)
            except ValueError:
                print("입력 형식 오류: 숫자만 입력 가능합니다.")
                valid = False
                break
        if valid and len(rows) == 3:
            return Pattern2D(3, rows)


def run_mode_1():
    print("\n#----------------------------------------")
    print("# [1] 필터 입력")
    print("#----------------------------------------")
    filter_a = get_3x3_input("필터 A")
    filter_b = get_3x3_input("필터 B")

    print("\n#----------------------------------------")
    print("# [2] 패턴 입력")
    print("#----------------------------------------")
    pattern = get_3x3_input("패턴")

    print("\n#----------------------------------------")
    print("# [3] MAC 결과")
    print("#----------------------------------------")

    score_a, time_a = measure_mac_time(pattern, filter_a)
    score_b, time_b = measure_mac_time(pattern, filter_b)
    avg_time = (time_a + time_b) / 2.0

    print(f"A 점수: {score_a:.16g}")
    print(f"B 점수: {score_b:.16g}")

    decision = evaluate_scores(score_a, score_b)
    if decision == "UNDECIDED":
        print(f"판정: 판정 불가 (|A-B| < {EPSILON})")
    elif decision == "Cross":
        print("판정: A")
    else:
        print("판정: B")

    print(f"연산 시간(평균/10회): {avg_time:.3f} ms")


# ==========================================
# 6. 모드 2: data.json 로드 및 분석
# ==========================================
def run_mode_2():
    json_path = "data.json"
    try:
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"\n[오류] '{json_path}' 파일을 찾을 수 없습니다.")
        return
    except json.JSONDecodeError:
        print(f"\n[오류] '{json_path}' 파일의 JSON 형식이 올바르지 않습니다.")
        return

    print("\n#----------------------------------------")
    print("# [1] 필터 로드")
    print("#----------------------------------------")

    raw_filters = data.get("filters", {})
    parsed_filters = {}

    for size_key, filter_dict in raw_filters.items():
        try:
            size_num = int(size_key.replace("size_", ""))
        except ValueError:
            continue

        parsed_filters[size_num] = {}
        for f_label_key, f_matrix in filter_dict.items():
            norm_f_label = normalize_label(f_label_key)
            parsed_filters[size_num][norm_f_label] = Pattern2D(
                size_num, f_matrix
            )

        loaded_labels = ", ".join(parsed_filters[size_num].keys())
        print(f"✓ {size_key:<7} 필터 로드 완료 ({loaded_labels})")

    print("\n#----------------------------------------")
    print("# [2] 패턴 분석 (라벨 정규화 적용)")
    print("#----------------------------------------")

    raw_patterns = data.get("patterns", {})
    total_tests = 0
    passed_tests = 0
    failed_tests = 0
    fail_details = []
    performance_records = {3: [], 5: [], 13: [], 25: []}

    for pat_key, pat_info in raw_patterns.items():
        total_tests += 1
        print(f"--- {pat_key} ---")

        try:
            parts = pat_key.split("_")
            size_num = int(parts[1])
        except (IndexError, ValueError):
            msg = f"패턴 키 '{pat_key}'에서 크기 N을 추출할 수 없음"
            print(f"FAIL: {msg}")
            failed_tests += 1
            fail_details.append((pat_key, msg))
            continue

        input_matrix = pat_info.get("input")
        expected_raw = pat_info.get("expected")
        expected_norm = normalize_label(expected_raw)

        if size_num not in parsed_filters:
            msg = f"해당 크기(size_{size_num})의 필터가 없음"
            print(f"FAIL: {msg}")
            failed_tests += 1
            fail_details.append((pat_key, msg))
            continue

        curr_filters = parsed_filters[size_num]
        if (
            len(input_matrix) != size_num
            or any(len(r) != size_num for r in input_matrix)
        ):
            msg = "패턴 크기 불일치"
            print(f"FAIL: {msg}")
            failed_tests += 1
            fail_details.append((pat_key, msg))
            continue

        pattern_obj = Pattern2D(size_num, input_matrix)
        cross_filter = curr_filters["Cross"]
        x_filter = curr_filters["X"]

        score_cross, t_cross = measure_mac_time(pattern_obj, cross_filter)
        score_x, t_x = measure_mac_time(pattern_obj, x_filter)
        avg_time = (t_cross + t_x) / 2.0

        if size_num in performance_records:
            performance_records[size_num].append(avg_time)

        decision = evaluate_scores(score_cross, score_x)

        print(f"Cross 점수: {score_cross:.16g}")
        print(f"X 점수:     {score_x:.16g}")

        if decision == expected_norm:
            print(
                f"판정: {decision} | expected: {expected_norm} | PASS"
            )
            passed_tests += 1
        else:
            reason = (
                "동점(UNDECIDED) 처리 규칙에 따라 FAIL"
                if decision == "UNDECIDED"
                else "판정 불일치"
            )
            print(
                f"판정: {decision} | expected: {expected_norm} | FAIL"
            )
            failed_tests += 1
            fail_details.append((pat_key, reason))

    print("\n#----------------------------------------")
    print("# [3] 성능 분석 (평균/10회)")
    print("#----------------------------------------")
    print(f"{'크기':<10} {'평균 시간(ms)':<15} {'연산 횟수(N²)':<12}")
    print("-" * 40)

    for sz in sorted(performance_records.keys()):
        times = performance_records[sz]
        if times:
            avg_ms = sum(times) / len(times)
        else:
            p = PatternGenerator.generate_cross(sz)
            f = PatternGenerator.generate_cross(sz)
            _, avg_ms = measure_mac_time(p, f)

        print(f"{f'{sz}×{sz}':<10} {avg_ms:<15.4f} {sz*sz:<12}")

    print("\n#----------------------------------------")
    print("# [4] 결과 요약")
    print("#----------------------------------------")
    print(f"총 테스트: {total_tests}개")
    print(f"통과: {passed_tests}개")
    print(f"실패: {failed_tests}개")

    if failed_tests > 0:
        print("\n실패 케이스:")
        for k, r in fail_details:
            print(f"- {k}: {r}")


# ==========================================
# 7. 모드 3: 보너스 문제 - 패턴 생성기 & 최적화
# ==========================================
def run_mode_3():
    print("\n#----------------------------------------")
    print("# [보너스] 패턴 생성기 및 최적화 비교")
    print("#----------------------------------------")

    while True:
        size_str = input(
            "생성할 패턴 크기 N을 입력하세요 (예: 5): "
        ).strip()
        if size_str.isdigit() and int(size_str) > 0:
            sz = int(size_str)
            break
        print("양의 정수를 입력하세요.")

    cross_p = PatternGenerator.generate_cross(sz)
    x_p = PatternGenerator.generate_x(sz)

    print(f"\n[생성된 {sz}x{sz} Cross 패턴]")
    cross_p.display()

    print(f"\n[생성된 {sz}x{sz} X 패턴]")
    x_p.display()

    # 1D vs 2D 성능 최적화 비교
    print("\n[연산 방식별 성능 비교 (100회 반복)]")

    # 2D 측정
    st = time.perf_counter()
    for _ in range(100):
        _ = mac_operation_2d(cross_p, cross_p)
    et = time.perf_counter()
    t_2d = ((et - st) / 100) * 1000.0

    # 1D 측정
    c_1d = cross_p.to_1d()
    total_e = sz * sz
    st = time.perf_counter()
    for _ in range(100):
        _ = mac_operation_1d(c_1d, c_1d, total_e)
    et = time.perf_counter()
    t_1d = ((et - st) / 100) * 1000.0

    diff_ratio = ((t_2d - t_1d) / t_2d) * 100.0 if t_2d > 0 else 0.0

    print(f"2D 이중 배열 MAC 연산 시간: {t_2d:.4f} ms")
    print(f"1D 플랫 배열 MAC 연산 시간: {t_1d:.4f} ms")
    print(f"메모리 최적화를 통한 성능 개선율: {diff_ratio:.1f}%")


# ==========================================
# 8. 메인 실행 제어
# ==========================================
def main():
    print("--- mini npu simulator ---")
    print("\n-모 드 선 택-")
    print("1. 사 용 자 입 력  (3x3)")
    print("2. data.json 분 석")
    print("3. 보 너 스 문 제 : 패 턴  생 성 기")

    while True:
        choice = input("선 택 : ").strip()
        if choice == "1":
            run_mode_1()
            break
        elif choice == "2":
            run_mode_2()
            break
        elif choice == "3":
            run_mode_3()
            break
        else:
            print("올바른 번호를 선택하세요 (1, 2, 3).")


if __name__ == "__main__":
    main()