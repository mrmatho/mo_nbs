import marimo

__generated_with = "0.18.3"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import pandas as pd
    from class_allocation import (
        load_data,
        build_friendship_graph,
        allocate_groups,
        validate_groups,
    )
    return (
        allocate_groups,
        build_friendship_graph,
        load_data,
        mo,
        pd,
        validate_groups,
    )


@app.cell
def _(mo):
    mo.md("""
    # Student Group Allocation System

    This system allocates students into balanced groups while trying to ensure
    each student has at least one friend in their group.

    **Priority Order:**
    1. Equal group sizes (±1 student variance)
    2. At least 1 friend per student (best effort)
    """)
    return


@app.cell
def _(mo):
    # File upload control
    file_upload = mo.ui.file(
        filetypes=[".csv", ".xlsx", ".xls"],
        multiple=False,
        label="Upload Student Data File",
    )

    mo.md(f"""
    ## 1. Upload Student Data

    Upload a CSV or Excel file with the following columns:
    - Student Name
    - Friend 1
    - Friend 2
    - Friend 3
    - Friend 4

    {file_upload}
    """)
    return (file_upload,)


@app.cell
def _(mo):
    # Similarity threshold slider
    similarity_slider = mo.ui.slider(
        start=50,
        stop=100,
        step=5,
        value=85,
        label="Fuzzy Matching Threshold (%)",
        show_value=True,
    )

    # Number of groups slider
    num_groups_slider = mo.ui.slider(
        start=2,
        stop=12,
        step=1,
        value=6,
        label="Number of Groups",
        show_value=True,
    )

    mo.md(f"""
    ## 2. Configure Settings

    **Fuzzy Matching Threshold**: How similar must friend names be to match with student names?
    - Higher = stricter matching (fewer false matches, might miss typos)
    - Lower = more lenient (catches more typos, might have false matches)

    {similarity_slider}

    **Number of Groups**: How many groups should students be divided into?

    {num_groups_slider}
    """)
    return num_groups_slider, similarity_slider


@app.cell
def _(file_upload, load_data, mo):
    # Load the data when file is uploaded
    if file_upload.value:
        try:
            # Save uploaded file temporarily
            import tempfile
            import os

            suffix = os.path.splitext(file_upload.name())[1]
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                tmp.write(file_upload.contents())
                tmp_path = tmp.name

            df = load_data(tmp_path)

            # Clean up temp file
            os.unlink(tmp_path)

            data_loaded = True
            load_message = mo.md(f"✅ **Loaded {len(df)} students successfully!**")
        except Exception as e:
            df = None
            data_loaded = False
            load_message = mo.md(f"❌ **Error loading file:** {str(e)}")
    else:
        df = None
        data_loaded = False
        load_message = mo.md("⏳ *Waiting for file upload...*")

    load_message
    return data_loaded, df


@app.cell
def _(data_loaded, df, mo):
    # Display student data preview
    if data_loaded and df is not None:
        mo.md(f"""
        ## 3. Data Preview

        **Total Students:** {len(df)}

        Here's a preview of your data:
        """)
    return


@app.cell
def _(data_loaded, df, mo):
    # Show data table
    if data_loaded and df is not None:
        df_show = mo.ui.data_editor(df)
        df_show
    return


@app.cell
def _(build_friendship_graph, data_loaded, df, mo, similarity_slider):
    # Build friendship graph and show matching results
    if data_loaded and df is not None:
        threshold = similarity_slider.value
        friendship_graph = build_friendship_graph(df, threshold=threshold)

        # Calculate some stats
        total_friendships = sum(
            len(friends) for friends in friendship_graph.values()
        )
        students_with_friends = sum(
            1 for friends in friendship_graph.values() if len(friends) > 0
        )
        students_without_friends = len(df) - students_with_friends

        mo.md(f"""
        ## 4. Friendship Matching Results

        Using threshold of **{threshold}%** similarity:

        - **Total friendship connections found:** {total_friendships}
        - **Students with at least 1 friend match:** {students_with_friends}
        - **Students with no friend matches:** {students_without_friends}
        """)
    else:
        friendship_graph = None

    friendship_graph
    return (friendship_graph,)


@app.cell
def _(data_loaded, friendship_graph, mo, pd):
    # Show friendship details
    if data_loaded and friendship_graph is not None:
        # Create a summary table
        friendship_summary = []
        for student, friends in friendship_graph.items():
            friendship_summary.append(
                {
                    "Student": student,
                    "Number of Friends": len(friends),
                    "Friends": ", ".join(friends) if friends else "None",
                }
            )

        friendship_df = pd.DataFrame(friendship_summary)
        friendship_df = friendship_df.sort_values(
            "Number of Friends", ascending=False
        )

        _out = mo.hstack([mo.md("### Friendship Details"), friendship_df])

        _out
    return (friendship_df,)


@app.cell
def _(data_loaded, friendship_df):
    if data_loaded and friendship_df is not None:
        friendship_df
        friendship_df
    return


@app.cell
def _(
    allocate_groups,
    data_loaded,
    df,
    friendship_graph,
    mo,
    num_groups_slider,
):
    # Allocate groups
    if data_loaded and df is not None and friendship_graph is not None:
        num_groups = num_groups_slider.value
        groups = allocate_groups(df, friendship_graph, num_groups=num_groups)

        _out = mo.md(f"""
        ## 5. Group Allocation

        Students have been allocated into **{num_groups} groups**.
        """)
    else:
        groups = None
        num_groups = 6
        _out = "Meh"

    _out
    return (groups,)


@app.cell
def _(data_loaded, friendship_graph, groups, mo, validate_groups):
    # Validate and show results
    if data_loaded and groups is not None and friendship_graph is not None:
        validation = validate_groups(groups, friendship_graph)

        _out = mo.md(f"""
        ## 6. Validation Results

        ### Group Size Balance
        - **Group sizes:** {validation["group_sizes"]}
        - **Min size:** {validation["min_group_size"]} | **Max size:** {validation["max_group_size"]} | **Variance:** {validation["group_size_variance"]}

        ### Friend Satisfaction
        - **Satisfaction rate:** {validation["satisfaction_rate"]}% (students with ≥1 friend in their group)
        - **Average friends per student in group:** {validation["average_friends_per_student"]}

        ### Distribution of Friends per Student
        - **0 friends:** {validation["students_with_friends"][0]} students
        - **1 friend:** {validation["students_with_friends"][1]} students
        - **2 friends:** {validation["students_with_friends"][2]} students
        - **3 friends:** {validation["students_with_friends"][3]} students
        - **4+ friends:** {validation["students_with_friends"][4]} students
        """)
    else:
        validation = None
        _out = "meh"
    _out
    return (validation,)


@app.cell
def _(data_loaded, groups, mo):
    # Show groups in detail
    _out = ""
    if data_loaded and groups is not None:
        _out = mo.md("### Detailed Group Assignments")
    _out
    return


@app.cell
def _(data_loaded, friendship_graph, groups, pd):
    # Create detailed group display
    if data_loaded and groups is not None and friendship_graph is not None:
        group_details = []

        for idx, group in enumerate(groups, 1):
            for _student in group:
                _friends = friendship_graph.get(_student, [])
                friends_in_group = [f for f in _friends if f in group]

                group_details.append(
                    {
                        "Group": idx,
                        "Student": _student,
                        "Friends in Group": len(friends_in_group),
                        "Friend Names": ", ".join(friends_in_group)
                        if friends_in_group
                        else "None",
                    }
                )

        groups_df = pd.DataFrame(group_details)
    groups_df
    return (groups_df,)


@app.cell
def _(df, friendship_graph, groups, pd):
    # Enforce BL Hums constraint: BL Hums == "Yes" must be in groups 4, 5, or 6
    # Assumes df, groups, friendship_graph are defined

    # Build a mapping from student to current group index (1-based)
    _student_to_group = {}
    for _idx, _group in enumerate(groups, start=1):
        for _s in _group:
            _student_to_group[_s] = _idx

    # Identify BL Hums students
    _bl_hums_students = set(
        df.loc[
            df["BL Hums"].astype(str).str.strip().str.lower() == "yes",
            "Student Name",
        ]
        .astype(str)
        .tolist()
    )


    # Helper to count friends-in-group for a student given groups
    def _friends_in_group(_student, _group_members, _friendship_graph):
        _friends = _friendship_graph.get(_student, [])
        return sum(1 for _f in _friends if _f in _group_members)


    # Prepare working copy of groups as list of lists
    _adjusted_groups = [list(g) for g in groups]

    # Target groups for BL Hums
    _target_groups = {4, 5, 6}
    _non_target_groups = {1, 2, 3}

    # Collect BL Hums students in wrong groups
    _misplaced = [
        s
        for s in _bl_hums_students
        if _student_to_group.get(s) in _non_target_groups
    ]

    # Try to move each misplaced BL Hums student into a target group
    for _student in _misplaced:
        _current_group_idx = _student_to_group[_student]
        _current_group = _adjusted_groups[_current_group_idx - 1]

        # Evaluate best swap option among target groups
        _best_swap = None  # (new_group_idx, swap_candidate or None, delta_friends)
        for _t_idx in sorted(_target_groups):
            _target_group = _adjusted_groups[_t_idx - 1]

            # Option 1: direct move if sizes allow ±1 variance
            # Keep strict balance by swapping if sizes are equal; allow move if target is smaller
            _can_direct_move = len(_target_group) < len(_current_group)
            if _can_direct_move:
                _friends_curr = _friends_in_group(
                    _student, _current_group, friendship_graph
                )
                _friends_tgt = _friends_in_group(
                    _student, _target_group, friendship_graph
                )
                _delta = _friends_tgt - _friends_curr
                # Favor direct move with non-negative delta
                _candidate = ("direct", None, _delta)
                if (_best_swap is None) or (_candidate[2] > _best_swap[2]):
                    _best_swap = (_t_idx, None, _delta)

            # Option 2: swap with a non-BL Hums student in target group
            for _swap_candidate in _target_group:
                if _swap_candidate in _bl_hums_students:
                    continue  # don't move BL Hums out of target groups

                # Compute friend impact for both
                _friends_student_curr = _friends_in_group(
                    _student, _current_group, friendship_graph
                )
                _friends_student_tgt = _friends_in_group(
                    _student, _target_group, friendship_graph
                )
                _delta_student = _friends_student_tgt - _friends_student_curr

                _swap_curr_group_friends = _friends_in_group(
                    _swap_candidate, _target_group, friendship_graph
                )
                _swap_new_group_friends = _friends_in_group(
                    _swap_candidate, _current_group, friendship_graph
                )
                _delta_swap = _swap_new_group_friends - _swap_curr_group_friends

                # Score: prioritize improving or preserving BL Hums student's friend count, then minimize loss for swap candidate
                _score = (_delta_student, -max(0, -_delta_swap))
                if _best_swap is None or _score > (_best_swap[2], 0):
                    _best_swap = (_t_idx, _swap_candidate, _delta_student)

        # Apply the best available move/swap if it exists
        if _best_swap is not None:
            _t_idx, _swap_candidate, _ = _best_swap
            _target_group = _adjusted_groups[_t_idx - 1]

            if _swap_candidate is None:
                # Direct move
                _current_group.remove(_student)
                _target_group.append(_student)
                _student_to_group[_student] = _t_idx
            else:
                # Swap
                _current_group.remove(_student)
                _target_group.remove(_swap_candidate)
                _current_group.append(_swap_candidate)
                _target_group.append(_student)

                _student_to_group[_student] = _t_idx
                _student_to_group[_swap_candidate] = _current_group_idx

    # Output adjusted groups and an updated groups_df
    _adjusted_groups_df = pd.DataFrame(
        [
            {
                "Group": idx,
                "Student": s,
                "Friends in Group": _friends_in_group(
                    s, _adjusted_groups[idx - 1], friendship_graph
                ),
                "Friend Names": ", ".join(
                    [
                        f
                        for f in friendship_graph.get(s, [])
                        if f in _adjusted_groups[idx - 1]
                    ]
                )
                or "None",
            }
            for idx, grp in enumerate(_adjusted_groups, start=1)
            for s in grp
        ]
    )

    _adjusted_groups_df
    return


@app.cell
def _(df, friendship_graph, groups, pd):
    # Enforce 8DEF constraint: 8DEF == "Yes" must be in groups 4, 5, or 6
    # Reuses df, groups, friendship_graph, and any previous _adjusted_groups if defined

    # Start from previously adjusted groups if available, otherwise original groups
    _adjusted_groups_2 = [
        list(g)
        for g in (_adjusted_groups if " _adjusted_groups" in globals() else groups)
    ]

    # Build mapping from student to current group index (1-based)
    _student_to_group_2 = {}
    for _idx2, _group2 in enumerate(_adjusted_groups_2, start=1):
        for _s2 in _group2:
            _student_to_group_2[_s2] = _idx2

    # Identify 8DEF students
    _8def_students = set(
        df.loc[
            df["8DEF"].astype(str).str.strip().str.lower() == "yes", "Student Name"
        ]
        .astype(str)
        .tolist()
    )

    # Identify BL Hums students to avoid moving them out of target groups
    _bl_hums_students_2 = set(
        df.loc[
            df["BL Hums"].astype(str).str.strip().str.lower() == "yes",
            "Student Name",
        ]
        .astype(str)
        .tolist()
    )


    # Helper for friends-in-group
    def _friends_in_group_2(_student, _group_members, _friendship_graph):
        _friends = _friendship_graph.get(_student, [])
        return sum(1 for _f in _friends if _f in _group_members)


    _target_groups_2 = {4, 5, 6}
    _non_target_groups_2 = {1, 2, 3}

    # Collect 8DEF students currently in non-target groups
    _misplaced_8def = [
        s
        for s in _8def_students
        if _student_to_group_2.get(s) in _non_target_groups_2
    ]

    # Try to move each misplaced 8DEF student into a target group, without harming BL Hums placements
    for _student2 in _misplaced_8def:
        _current_group_idx2 = _student_to_group_2[_student2]
        _current_group2 = _adjusted_groups_2[_current_group_idx2 - 1]

        _best_swap2 = None  # (new_group_idx, swap_candidate or None, delta_friends_for_student)
        for _t_idx2 in sorted(_target_groups_2):
            _target_group2 = _adjusted_groups_2[_t_idx2 - 1]

            # Option 1: direct move if target is smaller (helps balance) or equal (allowed if we keep variance within ±1)
            _can_direct_move2 = len(_target_group2) < len(_current_group2)
            if _can_direct_move2:
                _friends_curr2 = _friends_in_group_2(
                    _student2, _current_group2, friendship_graph
                )
                _friends_tgt2 = _friends_in_group_2(
                    _student2, _target_group2, friendship_graph
                )
                _delta2 = _friends_tgt2 - _friends_curr2
                _candidate2 = ("direct", None, _delta2)
                if (_best_swap2 is None) or (_candidate2[2] > _best_swap2[2]):
                    _best_swap2 = (_t_idx2, None, _delta2)

            # Option 2: swap with a non-BL Hums student in the target group
            for _swap_candidate2 in _target_group2:
                if _swap_candidate2 in _bl_hums_students_2:
                    continue  # never move BL Hums out of target groups

                # Compute friend impact for both
                _friends_student_curr2 = _friends_in_group_2(
                    _student2, _current_group2, friendship_graph
                )
                _friends_student_tgt2 = _friends_in_group_2(
                    _student2, _target_group2, friendship_graph
                )
                _delta_student2 = _friends_student_tgt2 - _friends_student_curr2

                _swap_curr_group_friends2 = _friends_in_group_2(
                    _swap_candidate2, _target_group2, friendship_graph
                )
                _swap_new_group_friends2 = _friends_in_group_2(
                    _swap_candidate2, _current_group2, friendship_graph
                )
                _delta_swap2 = _swap_new_group_friends2 - _swap_curr_group_friends2

                # Score: prioritize improving or preserving the 8DEF student's friend count; minimize loss for swap candidate
                _score2 = (_delta_student2, -max(0, -_delta_swap2))
                if _best_swap2 is None or _score2 > (_best_swap2[2], 0):
                    _best_swap2 = (_t_idx2, _swap_candidate2, _delta_student2)

        # Apply the best available move/swap if it exists
        if _best_swap2 is not None:
            _t_idx2, _swap_candidate2, _ = _best_swap2
            _target_group2 = _adjusted_groups_2[_t_idx2 - 1]

            if _swap_candidate2 is None:
                # Direct move
                _current_group2.remove(_student2)
                _target_group2.append(_student2)
                _student_to_group_2[_student2] = _t_idx2
            else:
                # Swap
                _current_group2.remove(_student2)
                _target_group2.remove(_swap_candidate2)
                _current_group2.append(_swap_candidate2)
                _target_group2.append(_student2)
                _student_to_group_2[_student2] = _t_idx2
                _student_to_group_2[_swap_candidate2] = _current_group_idx2

    # Output final adjusted groups after 8DEF constraint and a dataframe for display
    _adjusted_groups_8def_df = pd.DataFrame(
        [
            {
                "Group": idx,
                "Student": s,
                "Friends in Group": _friends_in_group_2(
                    s, _adjusted_groups_2[idx - 1], friendship_graph
                ),
                "Friend Names": ", ".join(
                    [
                        f
                        for f in friendship_graph.get(s, [])
                        if f in _adjusted_groups_2[idx - 1]
                    ]
                )
                or "None",
            }
            for idx, grp in enumerate(_adjusted_groups_2, start=1)
            for s in grp
        ]
    )

    _adjusted_groups_8def_df
    return


@app.cell
def _(data_loaded, mo, validation):
    # Show students with no friends
    if (
        data_loaded
        and validation is not None
        and validation["students_with_0_friends"] > 0
    ):
        _out = mo.md(f"""
        ### ⚠️ Students Without Friends in Their Group

        The following **{validation["students_with_0_friends"]} students** do not have any of their listed friends in their group:

        {", ".join(validation["students_without_friends_list"])}
        """)

    _out
    return


@app.cell
def _(df, friendship_graph, groups, pd):
    # Enforce 8DEF constraint: 8DEF == "Yes" must be in groups 4, 5, or 6
    # Reuses df, groups, friendship_graph, and any previous _adjusted_groups if defined

    # Start from previously adjusted groups if available, otherwise original groups
    _adjusted_groups_2 = [
        list(g)
        for g in (_adjusted_groups if " _adjusted_groups" in globals() else groups)
    ]

    # Build mapping from student to current group index (1-based)
    _student_to_group_2 = {}
    for _idx2, _group2 in enumerate(_adjusted_groups_2, start=1):
        for _s2 in _group2:
            _student_to_group_2[_s2] = _idx2

    # Identify 8DEF students
    _8def_students = set(
        df.loc[
            df["8DEF"].astype(str).str.strip().str.lower() == "yes", "Student Name"
        ]
        .astype(str)
        .tolist()
    )

    # Identify BL Hums students to avoid moving them out of target groups
    _bl_hums_students_2 = set(
        df.loc[
            df["BL Hums"].astype(str).str.strip().str.lower() == "yes",
            "Student Name",
        ]
        .astype(str)
        .tolist()
    )


    # Helper for friends-in-group
    def _friends_in_group_2(_student, _group_members, _friendship_graph):
        _friends = _friendship_graph.get(_student, [])
        return sum(1 for _f in _friends if _f in _group_members)


    _target_groups_2 = {4, 5, 6}
    _non_target_groups_2 = {1, 2, 3}

    # Collect 8DEF students currently in non-target groups
    _misplaced_8def = [
        s
        for s in _8def_students
        if _student_to_group_2.get(s) in _non_target_groups_2
    ]

    # Try to move each misplaced 8DEF student into a target group, without harming BL Hums placements
    for _student2 in _misplaced_8def:
        _current_group_idx2 = _student_to_group_2[_student2]
        _current_group2 = _adjusted_groups_2[_current_group_idx2 - 1]

        _best_swap2 = None  # (new_group_idx, swap_candidate or None, delta_friends_for_student)
        for _t_idx2 in sorted(_target_groups_2):
            _target_group2 = _adjusted_groups_2[_t_idx2 - 1]

            # Option 1: direct move if target is smaller (helps balance) or equal (allowed if we keep variance within ±1)
            _can_direct_move2 = len(_target_group2) < len(_current_group2)
            if _can_direct_move2:
                _friends_curr2 = _friends_in_group_2(
                    _student2, _current_group2, friendship_graph
                )
                _friends_tgt2 = _friends_in_group_2(
                    _student2, _target_group2, friendship_graph
                )
                _delta2 = _friends_tgt2 - _friends_curr2
                _candidate2 = ("direct", None, _delta2)
                if (_best_swap2 is None) or (_candidate2[2] > _best_swap2[2]):
                    _best_swap2 = (_t_idx2, None, _delta2)

            # Option 2: swap with a non-BL Hums student in the target group
            for _swap_candidate2 in _target_group2:
                if _swap_candidate2 in _bl_hums_students_2:
                    continue  # never move BL Hums out of target groups

                # Compute friend impact for both
                _friends_student_curr2 = _friends_in_group_2(
                    _student2, _current_group2, friendship_graph
                )
                _friends_student_tgt2 = _friends_in_group_2(
                    _student2, _target_group2, friendship_graph
                )
                _delta_student2 = _friends_student_tgt2 - _friends_student_curr2

                _swap_curr_group_friends2 = _friends_in_group_2(
                    _swap_candidate2, _target_group2, friendship_graph
                )
                _swap_new_group_friends2 = _friends_in_group_2(
                    _swap_candidate2, _current_group2, friendship_graph
                )
                _delta_swap2 = _swap_new_group_friends2 - _swap_curr_group_friends2

                # Score: prioritize improving or preserving the 8DEF student's friend count; minimize loss for swap candidate
                _score2 = (_delta_student2, -max(0, -_delta_swap2))
                if _best_swap2 is None or _score2 > (_best_swap2[2], 0):
                    _best_swap2 = (_t_idx2, _swap_candidate2, _delta_student2)

        # Apply the best available move/swap if it exists
        if _best_swap2 is not None:
            _t_idx2, _swap_candidate2, _ = _best_swap2
            _target_group2 = _adjusted_groups_2[_t_idx2 - 1]

            if _swap_candidate2 is None:
                # Direct move
                _current_group2.remove(_student2)
                _target_group2.append(_student2)
                _student_to_group_2[_student2] = _t_idx2
            else:
                # Swap
                _current_group2.remove(_student2)
                _target_group2.remove(_swap_candidate2)
                _current_group2.append(_swap_candidate2)
                _target_group2.append(_student2)
                _student_to_group_2[_student2] = _t_idx2
                _student_to_group_2[_swap_candidate2] = _current_group_idx2

    # Output final adjusted groups after 8DEF constraint and a dataframe for display
    _adjusted_groups_8def_df = pd.DataFrame(
        [
            {
                "Group": idx,
                "Student": s,
                "Friends in Group": _friends_in_group_2(
                    s, _adjusted_groups_2[idx - 1], friendship_graph
                ),
                "Friend Names": ", ".join(
                    [
                        f
                        for f in friendship_graph.get(s, [])
                        if f in _adjusted_groups_2[idx - 1]
                    ]
                )
                or "None",
            }
            for idx, grp in enumerate(_adjusted_groups_2, start=1)
            for s in grp
        ]
    )

    _adjusted_groups_8def_df
    return


@app.cell
def _(df, friendship_graph, groups, pd):
    # Start from the current groups
    _final_groups = [list(g) for g in groups]

    # Build mapping from student to current group index (1-based)
    _student_to_group_final = {}
    for _idx, _group in enumerate(_final_groups, start=1):
        for _s in _group:
            _student_to_group_final[_s] = _idx

    # Identify constrained students
    _bl_hums = set(
        df.loc[
            df["BL Hums"].astype(str).str.strip().str.lower() == "yes", "Student Name"
        ].astype(str).tolist()
    )
    _8def = set(
        df.loc[
            df["8DEF"].astype(str).str.strip().str.lower() == "yes", "Student Name"
        ].astype(str).tolist()
    )

    # Helper: friends-in-group count
    def _friends_in_group_final(_student, _group_members, _friendship_graph):
        _friends = _friendship_graph.get(_student, [])
        return sum(1 for _f in _friends if _f in _group_members)

    _target_groups_final = {4, 5, 6}
    _non_target_groups_final = {1, 2, 3}

    # Order of moves: BL Hums first (higher priority), then 8DEF
    _to_move_priority = list(_bl_hums) + [s for s in _8def if s not in _bl_hums]

    # Try to place each constrained student into target groups (4,5,6)
    for _student in _to_move_priority:
        _current_idx = _student_to_group_final.get(_student)
        if _current_idx in _target_groups_final:
            continue  # already in a target group

        # Skip if student not found in mapping (robustness)
        if _current_idx is None:
            continue

        _current_group = _final_groups[_current_idx - 1]
        _best_action = None  # (new_group_idx, swap_candidate or None, delta_friends_for_student)

        for _t_idx in sorted(_target_groups_final):
            _target_group = _final_groups[_t_idx - 1]

            # Option 1: direct move if it helps balance (target smaller than current)
            _can_direct_move = len(_target_group) < len(_current_group)
            if _can_direct_move:
                _friends_curr = _friends_in_group_final(_student, _current_group, friendship_graph)
                _friends_tgt = _friends_in_group_final(_student, _target_group, friendship_graph)
                _delta = _friends_tgt - _friends_curr
                _candidate = (_t_idx, None, _delta)
                if (_best_action is None) or (_candidate[2] > _best_action[2]):
                    _best_action = _candidate

            # Option 2: swap with a non-constrained student in target group to preserve balance
            for _swap_candidate in _target_group:
                # Never move BL Hums out of target groups; also prefer not to move 8DEF out
                if (_swap_candidate in _bl_hums) or (_swap_candidate in _8def):
                    continue

                # Compute friend impact for both
                _friends_student_curr = _friends_in_group_final(_student, _current_group, friendship_graph)
                _friends_student_tgt = _friends_in_group_final(_student, _target_group, friendship_graph)
                _delta_student = _friends_student_tgt - _friends_student_curr

                _swap_curr_group_friends = _friends_in_group_final(_swap_candidate, _target_group, friendship_graph)
                _swap_new_group_friends = _friends_in_group_final(_swap_candidate, _current_group, friendship_graph)
                _delta_swap = _swap_new_group_friends - _swap_curr_group_friends

                # Score: prioritize improving or preserving constrained student's friend count; minimize loss for swap candidate
                _score = (_delta_student, -max(0, -_delta_swap))
                if (_best_action is None) or (_score > (_best_action[2], 0)):
                    _best_action = (_t_idx, _swap_candidate, _delta_student)

        # Apply the best available action
        if _best_action is not None:
            _t_idx, _swap_candidate, _ = _best_action
            _target_group = _final_groups[_t_idx - 1]

            if _swap_candidate is None:
                # Direct move
                if _student in _current_group:
                    _current_group.remove(_student)
                    _target_group.append(_student)
                    _student_to_group_final[_student] = _t_idx
            else:
                # Swap
                if _student in _current_group and _swap_candidate in _target_group:
                    _current_group.remove(_student)
                    _target_group.remove(_swap_candidate)
                    _current_group.append(_swap_candidate)
                    _target_group.append(_student)
                    _student_to_group_final[_student] = _t_idx
                    _student_to_group_final[_swap_candidate] = _current_idx

    # Build the final dataframe with requested columns
    _requested_cols = [c for c in ["Friend 1", "Friend 2", "Friend 3", "Friend 4"] if c in df.columns]
    _requested_friends_series = (
        df[_requested_cols].astype(str).apply(lambda row: [v for v in row.values if v and v.lower() != "nan"], axis=1)
        if _requested_cols else pd.Series([[]]*len(df))
    )

    _student_info = df.set_index("Student Name")[["M/F"] + ([c for c in ["BL Hums", "8DEF"] if c in df.columns])].copy()
    _student_info["Requested friends"] = _requested_friends_series.values

    _final_df = pd.DataFrame(
        [
            {
                "Group": idx,
                "Student": s,
                "Friends in Group": _friends_in_group_final(s, _final_groups[idx - 1], friendship_graph),
                "Friend Names": ", ".join([f for f in friendship_graph.get(s, []) if f in _final_groups[idx - 1]]) or "None",
                "Gender": _student_info.loc[s, "M/F"] if "M/F" in _student_info.columns and s in _student_info.index else None,
                "Requested friends": ", ".join(_student_info.loc[s, "Requested friends"]) if s in _student_info.index else "",
                "BL Hums": _student_info.loc[s, "BL Hums"] if "BL Hums" in _student_info.columns and s in _student_info.index else None,
                "8DEF": _student_info.loc[s, "8DEF"] if "8DEF" in _student_info.columns and s in _student_info.index else None,
            }
            for idx, grp in enumerate(_final_groups, start=1)
            for s in grp
        ]
    )

    # Display the final adjusted groups dataframe
    _final_df
    return


@app.cell
def _(data_loaded, groups_df, mo):
    # Export option
    if data_loaded and groups_df is not None:
        _out = mo.md("""
        ## 7. Export Results

        You can download the group assignments as a CSV file by copying the table above
        or using the download functionality in your marimo notebook.
        """)

    _out
    return


@app.function
def optimize_groups_zero(groups, friendship_graph, df=None, target_groups={4,5,6}, max_iterations=1000, patience=100):
    # Constraints: keep group sizes balanced (swap only), don't move constrained students out of target groups
    bl_hums = set(
        df.loc[
            df["BL Hums"].astype(str).str.strip().str.lower() == "yes", "Student Name"
        ].astype(str).tolist()
    ) if df is not None and "BL Hums" in df.columns else set()

    def8 = set(
        df.loc[
            df["8DEF"].astype(str).str.strip().str.lower() == "yes", "Student Name"
        ].astype(str).tolist()
    ) if df is not None and "8DEF" in df.columns else set()

    constrained = bl_hums.union(def8)

    # Helpers
    def friends_in_group(student, group_members):
        friends = friendship_graph.get(student, [])
        return sum(1 for f in friends if f in group_members)

    def count_zero_friends(assignments):
        return sum(1 for idx, grp in enumerate(assignments, start=1) for s in grp if friends_in_group(s, grp) == 0)

    # Start from current groups
    current = [list(g) for g in groups]
    best = [list(g) for g in current]
    best_zero = count_zero_friends(best)

    import random
    rng = random.Random(42)

    no_improve_steps = 0
    iterations = 0

    # Build group index mapping
    def rebuild_mapping(assignments):
        m = {}
        for gi, grp in enumerate(assignments, start=1):
            for s in grp:
                m[s] = gi
        return m

    mapping = rebuild_mapping(current)

    # Collect candidates (students with 0 friends)
    def zero_friend_students(assignments):
        out = []
        for gi, grp in enumerate(assignments, start=1):
            for s in grp:
                if friends_in_group(s, grp) == 0:
                    out.append((s, gi))
        return out

    # Optimization loop: attempt beneficial swaps that reduce zero-friend count
    while iterations < max_iterations and no_improve_steps < patience:
        iterations += 1

        # Select a zero-friend student to try improving
        zfs = zero_friend_students(current)
        if not zfs:
            break  # perfect allocation achieved
        student, gi = rng.choice(zfs)
        group_i = current[gi - 1]

        # Build candidate swap partners from other groups
        candidates = []
        for gj, group_j in enumerate(current, start=1):
            if gj == gi:
                continue

            for partner in list(group_j):
                # Respect constraint: don't move constrained students out of target groups
                # If partner is constrained and currently in target group, skip swapping them out
                if (partner in constrained) and (gj in target_groups):
                    continue

                # Also avoid moving constrained student if they are in target group
                if (student in constrained) and (gi in target_groups) and (gj not in target_groups):
                    continue

                candidates.append((partner, gj))

        rng.shuffle(candidates)

        # Evaluate swaps to find best improvement in zero-friend count
        best_delta = 0
        best_swap = None

        for partner, gj in candidates:
            group_j = current[gj - 1]

            # Simulate swap
            if student not in group_i or partner not in group_j:
                continue

            # Compute zero-friend counts before
            before_zero = (
                sum(1 for s in group_i if friends_in_group(s, group_i) == 0) +
                sum(1 for s in group_j if friends_in_group(s, group_j) == 0)
            )

            # Apply swap virtually
            group_i.remove(student)
            group_j.remove(partner)
            group_i.append(partner)
            group_j.append(student)

            # Compute zero-friend counts after
            after_zero = (
                sum(1 for s in group_i if friends_in_group(s, group_i) == 0) +
                sum(1 for s in group_j if friends_in_group(s, group_j) == 0)
            )

            # Revert
            group_i.remove(partner)
            group_j.remove(student)
            group_i.append(student)
            group_j.append(partner)

            delta = before_zero - after_zero  # positive delta is good
            # Prefer swaps that improve student's own friends-in-group, tie-break by total improvement
            if delta > best_delta:
                # Also require that student's friends-in-group increases or stays same
                current_student_f = friends_in_group(student, group_i)
                current_partner_f = friends_in_group(partner, group_j)

                # After swap measures
                tmp_i = [x for x in group_i if x != student] + [partner]
                tmp_j = [x for x in group_j if x != partner] + [student]
                new_student_f = friends_in_group(student, tmp_j)
                new_partner_f = friends_in_group(partner, tmp_i)

                # Encourage student's improvement; don't severely penalize partner
                if (new_student_f >= current_student_f) and (new_partner_f >= current_partner_f - 1):
                    best_delta = delta
                    best_swap = (student, gi, partner, gj, new_student_f - current_student_f)

        # Apply best swap if any improvement found
        if best_swap is not None and best_delta > 0:
            student, gi, partner, gj, _ = best_swap
            group_i = current[gi - 1]
            group_j = current[gj - 1]
            if student in group_i and partner in group_j:
                group_i.remove(student)
                group_j.remove(partner)
                group_i.append(partner)
                group_j.append(student)
                mapping[student], mapping[partner] = gj, gi

            # Update best if global improved
            cur_zero = count_zero_friends(current)
            if cur_zero < best_zero:
                best_zero = cur_zero
                best = [list(g) for g in current]
                no_improve_steps = 0
            else:
                no_improve_steps += 1
        else:
            no_improve_steps += 1

    return best, best_zero


@app.cell
def _(df, friendship_graph, groups):
    # Run optimization before final groups processing
    optimized_groups, optimized_zero_count = optimize_groups_zero(groups, friendship_graph, df=df)

    # Summary of improvement
    optimized_summary = {
        "original_zero_count": sum(
            1 for idx, grp in enumerate(groups, start=1) for s in grp
            if sum(1 for f in friendship_graph.get(s, []) if f in grp) == 0
        ),
        "optimized_zero_count": optimized_zero_count,
        "iterations_effective": True if optimized_zero_count is not None else False,
    }

    optimized_summary
    return optimized_groups, optimized_summary


@app.cell
def _(df, friendship_graph, optimized_groups, pd):
    # Build final groups from optimized allocation, preserving downstream columns and logic
    _final_groups_optimized = [list(g) for g in optimized_groups]

    # Mapping
    _student_to_group_final_opt = {}
    for _idx, _group in enumerate(_final_groups_optimized, start=1):
        for _s in _group:
            _student_to_group_final_opt[_s] = _idx

    # Constrained sets
    _bl_hums_opt = set(
        df.loc[
            df["BL Hums"].astype(str).str.strip().str.lower() == "yes", "Student Name"
        ].astype(str).tolist()
    ) if "BL Hums" in df.columns else set()

    _8def_opt = set(
        df.loc[
            df["8DEF"].astype(str).str.strip().str.lower() == "yes", "Student Name"
        ].astype(str).tolist()
    ) if "8DEF" in df.columns else set()

    def _friends_in_group_final_opt(_student, _group_members, _friendship_graph):
        _friends = _friendship_graph.get(_student, [])
        return sum(1 for _f in _friends if _f in _group_members)

    # Requested friends aggregation
    _requested_cols_opt = [c for c in ["Friend 1", "Friend 2", "Friend 3", "Friend 4"] if c in df.columns]
    _requested_friends_series_opt = (
        df[_requested_cols_opt].astype(str).apply(lambda row: [v for v in row.values if v and v.lower() != "nan"], axis=1)
        if _requested_cols_opt else pd.Series([[]]*len(df))
    )

    _student_info_opt = df.set_index("Student Name")[["M/F"] + ([c for c in ["BL Hums", "8DEF"] if c in df.columns])].copy()
    _student_info_opt["Requested friends"] = _requested_friends_series_opt.values

    _final_df_optimized = pd.DataFrame(
        [
            {
                "Group": idx,
                "Student": s,
                "Friends in Group": _friends_in_group_final_opt(s, _final_groups_optimized[idx - 1], friendship_graph),
                "Friend Names": ", ".join([f for f in friendship_graph.get(s, []) if f in _final_groups_optimized[idx - 1]]) or "None",
                "Gender": _student_info_opt.loc[s, "M/F"] if "M/F" in _student_info_opt.columns and s in _student_info_opt.index else None,
                "Requested friends": ", ".join(_student_info_opt.loc[s, "Requested friends"]) if s in _student_info_opt.index else "",
                "BL Hums": _student_info_opt.loc[s, "BL Hums"] if "BL Hums" in _student_info_opt.columns and s in _student_info_opt.index else None,
                "8DEF": _student_info_opt.loc[s, "8DEF"] if "8DEF" in _student_info_opt.columns and s in _student_info_opt.index else None,
            }
            for idx, grp in enumerate(_final_groups_optimized, start=1)
            for s in grp
        ]
    )

    _final_df_optimized
    return


@app.cell
def _(mo, optimized_summary):
    mo.md(f"""
    ## Optimized Allocation to Reduce 0-Friend Students

    The optimization step attempts targeted swaps to reduce the number of students
    with zero friends in their group while maintaining group size balance and
    respecting constraints (BL Hums / 8DEF students are not moved out of target groups).

    - Original count of 0-friend students: {optimized_summary["original_zero_count"]}
    - Optimized count of 0-friend students: {optimized_summary["optimized_zero_count"]}

    The table above shows the optimized group assignments.
    """)
    return


if __name__ == "__main__":
    app.run()
