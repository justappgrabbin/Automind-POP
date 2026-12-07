from __future__ import annotations

from collections.abc import Iterable

from .body_energy import CENTER_ENERGY_GUIDES
from .channel_guides import CHANNEL_LINES
from .knowledge import AUTHORITY_GUIDES, DEFINITION_GUIDES, PROFILE_GUIDES
from .labels import (
    CENTER_LABELS,
    display_authority,
    display_authority_professional,
    display_channel_label,
    display_definition,
    display_gate_theme,
    display_incarnation_cross,
    display_not_self,
    display_profile,
    display_signature,
    display_strategy,
    display_type,
    normalize_center_title,
)
from .schema import HumanDesignChart, InterpretationMapItem, InterpretationMapSection


LINE_TALENTS = {
    1: "First investigate thoroughly and establish a reliable foundation, then be willing to put your judgment to the test in real life",
    2: "First discover your natural abilities in solitude, then wait for someone who truly sees you to call them forth",
    3: "Distinguish what works through personal trial and error, and ultimately turn the pitfalls you have encountered into experience that others can use",
    4: "Gain opportunities through long-term relationships of trust, and amplify your influence through your relationship network",
    5: "Turn complex problems into practical solutions while managing other people’s excessively high expectations of you",
    6: "Allow time to turn your experiences into an example for others, not through persuasion but through how you live",
}

CHANNEL_MISUSES = {
    "01-08": "Deliberately acting contrary to others to appear unique, and rushing to demand their understanding before your work is mature.",
    "02-14": "Continuing to increase your investment before the direction is confirmed, mistaking the ability to endure hardship for being on the right path.",
    "03-60": "Disliking restrictions and disorder, frequently overturning a new order just as it is beginning to take shape.",
    "04-63": "Using doubt to attack yourself or others without organizing that doubt into a question that can be tested.",
    "05-15": "Repeatedly disrupting your own daily routine to accommodate the pace of the outside world, ultimately relying on willpower to push through.",
    "06-59": "Crossing boundaries too early to establish intimacy, or shutting the door completely for fear of being hurt.",
    "07-31": "Rushing to lead the way without gaining the group’s recognition, making even sound judgments difficult for others to receive.",
    "09-52": "Focusing on unimportant details, digging ever deeper while moving ever farther away from the actual problem.",
    "10-20": "Performing authenticity to maintain a persona, so your words and present behavior begin to contradict each other.",
    "10-34": "Turning independence into refusal to collaborate, hearing every suggestion as interference with your autonomy.",
    "10-57": "Knowing in the first second that something is wrong, only to have that knowledge overridden later by rationalization and other people’s opinions.",
    "11-56": "Treating every interesting idea as a project that must be completed, constantly letting stories carry your attention away.",
    "12-22": "Forcing yourself to speak when your emotions and the timing are not right, then closing yourself off afterward because you were not understood.",
    "13-33": "Holding too many stories for others without withdrawing to process them, ultimately becoming weighed down by the past and its secrets.",
    "16-48": "Always feeling that you are not good enough and delaying taking the stage, until practice becomes an escape from real testing.",
    "17-62": "Using details to prove yourself right, forgetting first to confirm whether the other person actually needs this perspective.",
    "18-58": "Turning improvement into correcting other people, seeing nothing but shortcomings and losing vitality.",
    "19-49": "Failing to clarify your needs and principles in advance, enduring violations of your boundaries until you protect yourself by breaking things off.",
    "20-34": "Starting work at speed before a response has appeared, getting busy quickly and making mistakes just as quickly.",
    "20-57": "Constantly explaining your intuition to make it seem reasonable, thereby missing the clearest signal in the first second.",
    "21-45": "Turning responsibility into controlling everything, leaving others no space and tying yourself down with every resource problem.",
    "23-43": "Rushing to share an insight the moment it appears with people who are not ready, then mistaking their lack of understanding for a problem with yourself.",
    "24-61": "Forcing yourself to understand immediately, letting the same question circle repeatedly in your mind without new input.",
    "25-51": "Using shock to prove your courage, or treating every crisis as a test you must overcome alone.",
    "26-44": "Exaggerating value to close a deal, succeeding at persuasion in the short term while drawing down long-term trust.",
    "27-50": "Making care and responsibility your identity, giving indiscriminately and ultimately seeking repayment through grievance.",
    "28-38": "Continuing to fight to prove that something is meaningful, forgetting to check whether the fight is still worth it.",
    "29-46": "Committing too quickly and seeing things through to maintain your self-image, even when your body has long since stopped responding.",
    "30-41": "Immersing yourself in longing and imagination, mistaking expectations before an experience for reality that has already occurred.",
    "32-54": "Rushing to move upward while overlooking foundations, timing and reliable alliances, turning ambition into persistent anxiety.",
    "34-57": "Letting strength surge ahead while leaving intuition behind, only to realize afterward that you were proving yourself rather than protecting life.",
    "35-36": "Constantly seeking new experiences to escape boredom, entering the next one before you have processed the previous one.",
    "37-40": "Assuming that each person should understand giving and receiving, leaving agreements unclear until closeness gradually becomes indebtedness.",
    "39-55": "Stirring up emotions to confirm your influence, or mistaking a temporary low point for life losing its meaning.",
    "42-53": "Starting things repeatedly without wanting to finish them, leaving old cycles unclosed so new opportunities cannot truly unfold.",
    "47-64": "Demanding that fragments immediately fit together into an answer, mistaking insights that are still forming for your own confusion.",
}

CHANNEL_PRACTICES = {
    "02-14": "Choose one direction in which you are currently investing and keep a record for four consecutive weeks: is your body becoming stronger, and are resources accumulating? If neither is happening, stop increasing your investment for now.",
    "16-48": "Choose a skill in which you already have a foundation and publish a piece of work once a week for four consecutive weeks; use real feedback instead of “I am not ready yet.”",
    "21-45": "List the resources you must control, those you can delegate, and those requiring joint decisions; stop mixing these three kinds of responsibility.",
    "35-36": "After each new experience ends, write down one reusable judgment so the experience leaves more than just stimulation.",
}

AUTHORITY_PRACTICES = {
    "sacral": "Reframe questions as small questions that can be answered with “do I want to or not?” or “do I want it or not?” Record whether your body has energy or lacks it in the first second.",
    "solar-plexus": "Allow at least one night for important decisions; do not sign off on a final answer at either an emotional high or an emotional low.",
    "emotional": "Allow at least one night for important decisions; do not sign off on a final answer at either an emotional high or an emotional low.",
    "splenic": "First record whether you relax or tighten in the first second, then see whether later analysis has overridden it.",
    "ego": "Before agreeing, ask: is this something I truly want, or am I trying to prove that I am worthy?",
    "ego-manifested": "Before agreeing, ask: is this something I truly want, or am I trying to prove that I am worthy?",
    "ego-projected": "Say your desire aloud and listen to whether you are actually willing to make a commitment to it.",
    "self-projected": "Find someone who will not decide for you, say your options aloud, and listen for which statement sounds most like you.",
    "mental": "Try two different environments and talk separately with two trusted people, then compare which setting gives you greater clarity.",
    "outer-authority": "Try two different environments and talk separately with two trusted people, then compare which setting gives you greater clarity.",
    "lunar": "Observe major decisions over a complete lunar cycle; do not treat the state of any one day as the final conclusion.",
}


def build_report_sections(map_type: str, chart: HumanDesignChart) -> tuple[InterpretationMapSection, ...]:
    builders = {
        "body": _body_report,
        "channels": _channels_report,
        "wealth": _wealth_report,
        "talent": _talent_report,
        "relationship": _relationship_report,
        "mission": _mission_report,
    }
    builder = builders.get(map_type)
    return builder(chart) if builder else ()


def build_report_overview(map_type: str, chart: HumanDesignChart) -> str:
    summary = _summary(chart)
    channels = _channel_names(chart)
    profile = summary["profile"]
    overview = {
        "body": (
            f"Your body first uses “{summary['strategy']}” to enter into things, then uses {summary['authority_professional']} to confirm whether to continue."
            "What you really need to practice is not becoming better at analysis, but recognizing your own rhythm even when pressure arises."
        ),
        "channels": _channel_report_overview(channels),
        "wealth": (
            "Your wealth is not determined by an industry label, but by three things: whether the opportunities are right, whether your abilities can be delivered repeatedly, and whether your commitments have swallowed your profits."
            f"The combination of abilities you can use over the long term comes from {'、'.join(channels) or 'the right people and environments'}。"
        ),
        "talent": (
            f"Your talents cannot be understood from a single label. {profile}explains how your abilities mature, and "
            f"{'、'.join(channels) or 'the right environment'}explains which abilities naturally connect with each other. The point is not to prove what you can do, but to find the ability that has repeatedly been effective and is worth developing into your signature work."
        ),
        "relationship": (
            f"Whether a relationship is suitable does not depend on an abstract “best-matched Type,” but on whether the other person respects your decision-making rhythm and the way you connect through your {profile}, "
            "and whether you can still preserve your own feelings and boundaries when you grow close to someone."
        ),
        "mission": (
            f"The theme of your life mission is called “{summary['cross']}”. It is not a career answer, but a life question that recurs at different stages."
            "Whether the mission is genuine depends on whether long-term investment gives you greater vitality, whether your abilities accumulate, and whether others truly benefit as a result."
        ),
    }
    return overview.get(map_type, "")


def _channel_report_overview(channels: tuple[str, ...]) -> str:
    if not channels:
        return "Your chart has no permanently connected complete channels. The point is not to force yourself to maintain a fixed kind of output, but to recognize which people and environments allow the right abilities to emerge naturally."
    if len(channels) == 1:
        return (
            f"You have one stable channel: {channels[0]}. First understand the ability itself clearly, then see how it matures through your Profile and how your Authority determines when to use it; "
            "channels describe how you can operate; they do not decide for you whether the matter at hand is worth doing."
        )
    return (
        f"You have {len(channels)} stable channels: {'、'.join(channels)}。"
        "First understand each ability individually, then see how they form a complete action within the same task, and which misuse is turning your strengths into a drain."
    )


def _single_channel_integration(chart: HumanDesignChart, channel) -> InterpretationMapItem:
    summary = _summary(chart)
    name = _channel_name(channel)
    expression = CHANNEL_LINES.get(channel.code, "This circuit connects the resources of two centers into an ability that can be used repeatedly")
    return _item(
        key="channels.integration",
        title=f"{name}: how it enters your life",
        subtitle=f"{summary['profile']} determines the path to maturity, {summary['authority_professional']} determines whether to commit",
        basis=(f"Defined channels: {name}", f"Profile: {summary['profile']}", f"Authority：{summary['authority_professional']}"),
        user=(
            f"{name} is your only permanently connected complete circuit of ability, so it may be particularly noticeable in work and relationships: {expression}。"
            f"But this channel is not all of who you are, nor does it make decisions for you. It needs to be recognized along the path of your {summary['profile']} Profile, "
            f"and only after {summary['authority_professional']} has genuinely confirmed your commitment is it appropriate to apply it to the people and problems in front of you."
        ),
        scenes=("Only when others repeatedly come to you because of the results you produce in these kinds of problems does the channel change from a personal response into a recognizable ability.",),
        embodied=("You can acknowledge that this ability belongs to you without making every problem your own task simply because the ability is strong.",),
        blind=("Interpreting every opportunity as a place to use this ability because it recurs, overlooking who it is for and when it should be used.",),
        stuck=("The ability occasionally has a powerful impact but has no consistent examples; or you use it excessively as soon as you act, leaving only exhaustion afterward.",),
        causes=("Chart mechanism: defined channels are consistently present, but Strategy and Authority determine how you enter into specific matters; real-life scenario: acting immediately whenever someone needs something confuses ability with correct timing.",),
        practices=("Find three experiences in which this ability genuinely produced results, recording who invited or triggered you, how you confirmed your commitment, and what ultimately changed.",),
        followups=(f"Taking my other characteristics into account, {name}: with which people and problems is it most likely to be used correctly?",),
    )


def _multi_channel_integration(chart: HumanDesignChart, channels) -> InterpretationMapItem:
    summary = _summary(chart)
    names = tuple(_channel_name(channel) for channel in channels)
    return _item(
        key="channels.combination",
        title="How these channels work in succession on the same matter",
        subtitle=f"{summary['profile']} allows abilities to mature, {summary['authority_professional']} selects when to use them",
        basis=(
            *tuple(f"Defined channels: {name}" for name in names),
            f"Profile: {summary['profile']}",
            f"Authority：{summary['authority_professional']}",
        ),
        user=(
            f"Your {'、'.join(names)} coexist within the same person. In real work, they may appear in succession or be triggered by different situations; "
            "the key is not to find a separate identity for each channel, but to recognize the complete process that recurs when you solve a problem."
            f"This process needs to mature along the path of your {summary['profile']} Profile, with {summary['authority_professional']} filtering out matters that are not worth committing to."
        ),
        scenes=tuple(
            f"{_channel_name(channel)} brings the following concrete action: {CHANNEL_LINES.get(channel.code, 'Connecting two kinds of resources into a stable ability')}。"
            for channel in channels
        ),
        embodied=("You can use real examples to explain what each ability does within the process and clearly describe the type of problem it ultimately solves.",),
        blind=("Developing each channel into a new direction, so each ends up remaining at the conceptual level.",),
        stuck=("You have numerous abilities and interests, but others still do not know what kinds of problems they should come to you with.",),
        causes=("Chart mechanism: multiple channels operate simultaneously within the same person; real-life scenario: splitting them into separate identities according to terminology fragments what was originally a complete way of solving problems.",),
        practices=("Choose the three cases with the best results, mark which step each channel actually performed, and finally summarize in one sentence the problem this process solves across all three.",),
    )


def _channels_report(chart: HumanDesignChart) -> tuple[InterpretationMapSection, ...]:
    channels = tuple(chart.channels)
    if not channels:
        item = _item(
            key="channels.environmental-activation",
            title="Your abilities depend more on being connected through people and environments",
            subtitle="Having no fixed channels does not mean having no talents",
            basis=("Defined channels: none",),
            user=(
                "This chart has no permanently connected complete channels. You are more like a system highly responsive to its environment: different people, teams and relationships connect different abilities."
                "Therefore, what truly matters is not forcing yourself to maintain the same output forever, but recognizing which settings allow you to be clearer, stronger and more yourself."
            ),
            scenes=("When you do something naturally in one team but have no energy for it in another environment, it is often not because the ability has disappeared, but because the conditions for connecting it have changed.",),
            embodied=("Once your abilities mature, you no longer mistake fluidity for instability. Instead, you actively choose the people and settings that allow the right abilities to emerge and can clearly describe what those settings have in common.",),
            blind=("Treating an ability activated within a particular relationship as something you must maintain independently after leaving that relationship.",),
            stuck=("Constantly demanding stability from yourself while rarely checking whether the environment is suitable, ultimately interpreting a problem with the setting as a personal defect.",),
            causes=("Chart mechanism: without fixed channels, different abilities are connected through different people and environments; real-life scenario: expecting yourself to replicate your previous output after leaving a suitable team mistakes a change in environment for a decline in ability.",),
            practices=("List three situations in which you performed best and three that drained you most; compare the recurring differences in space, relationships, tasks and rhythm.",),
        )
        return (_section("channels-environment", "What environments allow you to bring out your abilities?", "When the same person changes environments, the abilities they can bring into use also change.", item),)

    details = tuple(_channel_detail_item(channel) for channel in channels)
    integration = _single_channel_integration(chart, channels[0]) if len(channels) == 1 else _multi_channel_integration(chart, channels)
    maturation_followup = (
        "Taking my real experiences into account, help me determine how best to develop this channel into a signature ability."
        if len(channels) == 1
        else "Taking my real experiences into account, help me determine which channel is most worth developing into a signature ability first."
    )
    maturation = _item(
        key="channels.maturation",
        title="Developing channels from natural responses into reliable abilities",
        subtitle="A genuinely reliable ability must have recurring evidence in real life",
        basis=tuple(f"Defined channels: {_channel_name(channel)}" for channel in channels),
        user=(
            "A channel being defined only means that this energy circuit will recur, not that it is already mature. Maturity involves three steps: first recognize when it naturally activates, "
            "then see what concrete results it brings to others, and finally learn not to misuse it in unsuitable situations."
        ),
        scenes=("Only when others can consistently say “I think of you when I encounter this kind of problem” does the channel begin to change from a personal response into a socially recognizable ability.",),
        embodied=("You know when to use your strengths and when to stop, no longer treating continuous output as proof of yourself.",),
        blind=("Remembering only the channel names without collecting any real-life examples, or never practicing systematically because the ability comes naturally.",),
        stuck=("The ability occasionally shines, but cannot be delivered repeatedly, and you cannot clearly explain what problem it solves.",),
        practices=("For the next four weeks, record only three things: the triggering situation, your key action, and the result the other person obtained. At the end of the month, retain only the recurring patterns.",),
        followups=(maturation_followup,),
    )
    return (
        _section("channels-details", "What ability does each channel bring?", "First look at how it naturally works, then at when it is likely to be overused.", *details),
        _section(
            "channels-combination",
            "How this ability enters your life" if len(channels) == 1 else "How these abilities work together",
            "The same ability can produce completely different results with different people and at different times." if len(channels) == 1 else "In real life, you are not the sum of several channels, but a complete way of doing things.",
            integration,
        ),
        _section("channels-maturation", "How to develop mature abilities", "Use examples, feedback and boundaries to turn occasional good performance into something you can do consistently.", maturation),
    )


def _channel_detail_item(channel) -> InterpretationMapItem:
    name = _channel_name(channel)
    expression = CHANNEL_LINES.get(channel.code, "This circuit combines the resources of two centers into an ability that can be used repeatedly")
    misuse = CHANNEL_MISUSES.get(channel.code, "Forcing yourself to use this ability at the wrong time turns talent into a means of proving yourself and a drain on your energy.")
    practice = CHANNEL_PRACTICES.get(
        channel.code,
        "Review three situations in which this ability emerged naturally; write down the triggering conditions, your key actions and the final results, and identify the repeatable elements.",
    )
    centers = " and ".join(_center_name(code) for code in channel.centers)
    return _item(
        key=f"channels.{channel.code}",
        title=name,
        subtitle=f"{centers}: a stable circuit of ability between them",
        basis=(f"Defined channels: {name}", f"Connected centers: {centers}"),
        user=(
            f"The core of this channel in you is not an abstract term, but this: {expression}。"
            f"For {name}, this ability often first appears as a natural response that you yourself may not think much of; "
            "when it is applied to the right problem, others will notice a clear difference in how you handle it and in the results."
        ),
        scenes=(f"In work, relationships or choices, pay attention to when you naturally perform this set of actions: {expression}。",),
        embodied=("When mature, you can use this ability consistently and explain what problems it genuinely helps with, without having to prove yourself everywhere.",),
        blind=(misuse,),
        stuck=(f"When this ability is blocked, common states include: {misuse}",),
        causes=(f"Chart mechanics: {name}is consistently present and repeatedly involved; real-life scenario: if the person, timing or problem is wrong, a natural response can easily be misused as excessive effort.",),
        practices=(practice,),
        followups=(f"Taking my other characteristics into account, {name}: in what kinds of real-life problems is it best suited to be used?",),
    )


def _body_report(chart: HumanDesignChart) -> tuple[InterpretationMapSection, ...]:
    summary = _summary(chart)
    authority_code = chart.summary.authority.code
    defined = _centers(chart, True)
    open_centers = _centers(chart, False)
    decision_key = "body.sacral-response-training" if authority_code == "sacral" else "body.decision-signal"
    decision = _item(
        key=decision_key,
        title="How your body tells you “yes” or “no”",
        subtitle=f"{summary['type']} · {summary['strategy']} · {summary['authority_professional']}",
        basis=_core_basis(chart),
        user=(
            f"You do not first think up a perfect answer and then act. The more effective sequence for you is that a concrete person, matter or option first appears in real life, "
            f"you enter through “{summary['strategy']}”, then let {summary['authority_professional']} provide the final confirmation."
            f"{_authority_guide(authority_code)}"
        ),
        scenes=("Use the same sequence when taking on a project, agreeing to meet, deciding whether to continue a relationship, or buying something important.",),
        embodied=(f"When you use this process in alignment, after acting you come closer to “{summary['signature']}”: your body may be tired, but it will not become increasingly tense and conflicted.",),
        blind=("The mind mistakes “it seems reasonable,” “everyone says it is good,” and “if I do not agree now I will miss out” for the body’s answer.",),
        stuck=(f"When you bypass your own way of deciding, the earliest signals are usually “{summary['not_self']}”, procrastination or having less and less energy as you proceed.",),
        causes=("Chart mechanism: entering an opportunity and making a decision are two steps; real-life scenario: when someone presses you for an answer, you may mistake answering quickly for clarity.",),
        practices=(AUTHORITY_PRACTICES.get(authority_code, "Leave room for important choices, and record your first response and how your body feels afterward."),),
        followups=("Take a real choice I made recently and guide me through judging it with my body.",),
    )
    stable_basis = tuple(f"{_center_name(center.code)}: Defined" for center in defined)
    if not stable_basis:
        stable_basis = ("Defined centers: none; all nine centers are open",)
    stable = _item(
        key="body.stable-resources",
        title="The relatively stable resources within your body",
        subtitle="These strengths are relatively stable in you",
        basis=stable_basis,
        user=(
            f"Your {'、'.join(_center_name(center.code) for center in defined)} are relatively stable resources."
            "Stability does not mean being strong every moment, but that when your state is suitable, you can more readily draw on these abilities repeatedly."
            if defined
            else "All nine of your centers remain open, and there is no area of energy that you need to fix permanently in the same form. You perceive and amplify what is present in fine detail, so your bodily resources come first from discerning your environment rather than forcing yourself to maintain stable output."
        ),
        scenes=tuple(
            f"{_center_name(center.code)}：{CENTER_ENERGY_GUIDES[center.code]['body']}"
            for center in defined
        ) or ("Your sense of stability depends more on the right environment, so choosing places and people matters more than forcing yourself to remain fixed.",),
        embodied=(
            "When you genuinely use these resources correctly, you do not need to prove anything to others; they naturally enter into your actions, expression and relationships."
            if defined
            else "When living in alignment, you allow your state to differ from day to day, while consistently recognizing which environments make you clear and which make you clouded.",
        ),
        blind=(
            "Stable resources can also be overused: being able to do something does not mean you should do it every time."
            if defined
            else "Mistaking the energy, certainty or sense of direction that others temporarily bring you for your own fixed identity, and forcing yourself to maintain it after leaving the situation.",
        ),
        stuck=(
            "Using stable abilities to put out fires over the long term leads to “others becoming increasingly dependent on you while you increasingly lose your own main direction.”"
            if defined
            else "Appearing to be a different self in front of different people, yet being unable to say clearly what you truly want when alone, then using commitments and a persona to create false stability.",
        ),
        causes=(
            "Chart mechanism: defined centers repeatedly provide relatively stable resources; real-life scenario: continually putting out fires for others because you can handle them turns a strength into an obligation."
            if defined
            else "Chart mechanism: the nine open centers continually sample and amplify environmental signals; real-life scenario: remaining in a high-pressure relationship or team for a long time leads you to mistake the state of your surroundings for your own nature.",
        ),
        practices=(
            "Identify the three most energy-draining things in the past week and distinguish which you did simply because you could, rather than because it was worth doing."
            if defined
            else "For two consecutive weeks, record your environment each day, the people you encounter, and how your body feels after leaving; find the recurring conditions that make you clear and those that make you clouded.",
        ),
    )
    if open_centers:
        pressure = _item(
            key="body.open-pressure-chain",
            title="Where pressure most easily enters",
            subtitle="These are the areas in which you more readily take on other people’s states",
            basis=tuple(f"{_center_name(center.code)}: Open" for center in open_centers),
            user=(
                f"Your open centers are {'、'.join(_center_name(center.code) for center in open_centers)}。"
                "Pressure usually does not crush you all at once. It first appears at one of these points, then draws you into speeding up, proving yourself, soothing others, or pushing through."
            ),
            scenes=tuple(
                f"{_center_name(center.code)}：{CENTER_ENERGY_GUIDES[center.code]['open_body']}"
                for center in open_centers
            ),
            blind=tuple(CENTER_ENERGY_GUIDES[center.code]["consumption"] for center in open_centers),
            stuck=tuple(
                f"{_center_name(center.code)}When you are swept along:{CENTER_ENERGY_GUIDES[center.code]['consumption']}"
                for center in open_centers
            ),
            causes=("Chart mechanism: open centers amplify signals in the immediate environment; real-life scenario: as soon as urgency, conflict, or comparison appears, you temporarily treat someone else’s state as your own task.",),
            practices=tuple(CENTER_ENERGY_GUIDES[center.code]["practice"] for center in open_centers[:3]),
            followups=("Based on the situations I encounter most often in life, determine which center the chain of pressure usually begins in.",),
        )
    else:
        pressure = _item(
            key="body.open-pressure-chain",
            title="How does pressure arise when every center is stable?",
            subtitle="The issue is not being amplified by others, but keeping your stable resources running at maximum capacity.",
            basis=("All nine centers are defined",),
            user=(
                "All nine of your centers are defined, so external influences are less likely to sweep your entire self along through an open center. Your main risk is instead relying too much on your own stability:"
                "Continuously thinking, expressing, taking responsibility, and working, until your body can only force you to stop through exhaustion or conflict."
            ),
            scenes=("The more things there are to do, the more likely you are to feel that every part of you can step up, so you take on judgment, advancement, soothing, delivery, and wrap-up all at once.",),
            embodied=("When mature, you can use all your stable resources and actively switch off the parts you do not need for now, without equating round-the-clock capability with round-the-clock responsibility.",),
            blind=("Others really do find it difficult to replace you, so you also find it increasingly difficult to delegate, ask for help, or admit that you do not want to do something today.",),
            stuck=("You are still functioning on the surface, but internally you remain irritated and tense, feeling intruded upon by every new demand.",),
            causes=("Chart mechanism: all nine centers continuously provide relatively stable resources; real-life scenario: when your team gets used to handing you every complex problem, being able to do something gradually becomes having to do it.",),
            practices=("Divide this week’s tasks into three columns: must be done by me, can be delegated, and can be stopped. Actually remove at least one item.",),
            followups=("I have no open centers. Which stable ability do I most need to prevent myself from overusing?",),
        )
    recovery = _item(
        key="body.recovery-order",
        title="In what order do you return to balance after your energy becomes disordered?",
        subtitle="First leave the situation that is making you increasingly disordered, then think about the next step.",
        basis=(f"Strategy：{summary['strategy']}", f"Authority：{summary['authority_professional']}", f"Number of open centers: {len(open_centers)}"),
        user="When your energy becomes disordered, recovery is not about forcing yourself to follow another correct method, but first stopping the intake of pressure from the situation. Wait until your body can hear itself again before deciding what comes next. Do not look for answers while still enveloped in the emotions and pressure of the situation.",
        scenes=("First, leave the high-pressure situation; second, narrow down the problem; third, confirm it through your own way of making decisions; fourth, deal only with the next thing.",),
        embodied=("After recovering, you will know again what is worth doing, what can wait, and what is not your responsibility at all.",),
        stuck=("If you keep thinking about how to satisfy everyone while resting, your body may have stopped, but the chain of pressure has not.",),
        practices=("Do this just once today: when you feel rushed, leave the situation for ten minutes. Do not solve the problem; simply record where your body feels tense and where it relaxes.",),
    )
    return (
        _section("body-decision", "How you make decisions", "Your body signals first; your mind then takes care of the arrangements.", decision),
        _section("body-resources", "The strengths you can use reliably", "Strengths can be used repeatedly, but can also become burdens when overused.", stable),
        _section("body-pressure", "Where you are most easily swept along", "Pressure often accumulates gradually through a familiar entry point rather than appearing suddenly.", pressure),
        _section("body-recovery", "What to do first when things become disordered", "First let your body become quiet again, then deal with the problem.", recovery),
    )


def _wealth_report(chart: HumanDesignChart) -> tuple[InterpretationMapSection, ...]:
    summary = _summary(chart)
    channels = tuple(chart.channels)
    route = _item(
        key="wealth.income-route",
        title="Where money is more likely to come from",
        subtitle="First choose the right things, then turn your abilities into results that others are willing to pay for.",
        basis=_core_basis(chart) + tuple(f"Channels: {_channel_name(channel)}" for channel in channels),
        user=(
            f"Your entry point into wealth must first follow “{summary['strategy']}”, rather than committing all your resources whenever you see a market trend."
            f"{summary['profile']} determines how others come to know and choose you;"
            f"{'Defined channels determine what you can deliver repeatedly.' if channels else 'Your abilities are more readily activated among the right people and environments; the setting for collaboration matters more than a fixed occupational label.'}"
        ),
        scenes=("When evaluating an income opportunity, consider three things at once: whether your body is willing, whether the ability can be used repeatedly, and whether completing the work can leave you with a case study or an asset.",),
        embodied=("When things flow well, income growth and the accumulation of abilities happen along the same path; you are not just exchanging work for cash, but also becoming increasingly irreplaceable.",),
        blind=("Looking only at the price of a single engagement ignores whether the project fragments your attention, damages your reputation, or consumes resources belonging to your real main direction.",),
        stuck=("You are very busy, have plenty of projects, and receive payments, but every project starts from zero, and after six months you still cannot clearly say what you have accumulated.",),
        practices=("Label each existing income source as cash flow, case studies, methods, relationships, or reusable assets; any item that provides only cash flow must be reassessed.",),
    )
    channel_items = (_wealth_channels_item(chart, channels),) if channels else (
        _item(
            key="wealth.environmental-value",
            title="Your value depends more on being connected through the environment.",
            subtitle="Having no fixed channels does not mean having no talents.",
            basis=("Defined channels: none",),
            user="Your combination of abilities is more fluid. Different parts of the same person can be activated around different teams, clients, and partners. Your wealth strategy is therefore not to force yourself to remain stable forever, but to select environments in which you can function naturally.",
            scenes=("Testing a collaboration on a small scale first suits you better than signing up for a long-term commitment at the outset.",),
            blind=("Staying in the wrong environment for a long time to prove your own stability will instead make your abilities increasingly dull.",),
            practices=("Record three kinds of collaborators who noticeably make you more capable and clear-thinking, and identify their shared conditions.",),
        ),
    )
    promise = _wealth_boundary_item(chart)
    plan = _item(
        key="wealth.asset-plan",
        title="Turn income into long-term assets.",
        subtitle="First spend 30 days seeing whether this direction produces real accumulation.",
        basis=(f"Profile: {summary['profile']}", f"Definition: {summary['definition']}", *tuple(f"Channels: {_channel_name(channel)}" for channel in channels)),
        user="The key to financial stability is not developing more directions simultaneously, but choosing a path your body is willing to invest in, that draws on repeatable abilities, and for which the market has already provided feedback, then continuing for an entire cycle.",
        scenes=("Turn a one-time service into a process, a case study into public evidence, repeated problems into a product, and relationships of trust into steady referrals.",),
        embodied=("You will gradually reduce income from temporary firefighting and increase income that is reusable, can command higher prices, and can be referred by others.",),
        stuck=("You try new directions every week, with plenty of short-term excitement, yet none has reached the stage where it can be priced and purchased again.",),
        practices=("Choose one ability that has already received real feedback. For four consecutive weeks, optimize only the same kind of delivery; each week record the need, result, the customer’s exact words, and reusable steps.",),
        followups=("Based on my actual work, help me select the main direction for wealth that is most worth testing for 30 days.",),
    )
    return (
        _section("wealth-route", "Where money is more likely to come from", "First look at what value you can create sustainably, then at which industry suits you.", route),
        _section("wealth-assets", "Which abilities can generate income?", "An ability that can genuinely be monetized must solve a clearly defined problem.", *channel_items),
        _section("wealth-boundaries", "How to set prices without overpromising", "Much of the loss comes not from an inability to make money, but from promising too much.", promise),
        _section("wealth-plan", "How to build long-term accumulation", "Gradually turn the experience left by a single delivery into case studies, methods, and assets.", plan),
    )


def _talent_report(chart: HumanDesignChart) -> tuple[InterpretationMapSection, ...]:
    summary = _summary(chart)
    profile_code = chart.summary.profile.code
    profile = _profile_item(chart)
    channels = tuple(chart.channels)
    channel_items = tuple(_talent_channel_item(chart, channel) for channel in channels) if channels else (
        _item(
            key="talent.environmental-combination",
            title="Your talents come together through relationships and environments.",
            subtitle="Fluidity is not a weakness, but high sensitivity to the environment.",
            basis=("Defined channels: none",),
            user="You do not have a permanently connected ability pathway, so do not invalidate yourself by asking, “Why can’t I always produce consistently?” You are more of a combinational talent: different people and settings allow you to draw on different parts.",
            scenes=("Short projects, cross-team work, consultative collaborations, or diverse environments often reveal your abilities more readily than being locked into a single role for a long time.",),
            blind=("Treating an ability activated in a particular environment as something you must continue maintaining even after leaving that environment.",),
            practices=("Compare three situations in which you performed particularly well. First identify what their environments have in common, then what the abilities have in common.",),
        ),
    )
    defined = _centers(chart, True)
    center_basis = tuple(f"{_center_name(center.code)}: Defined" for center in defined)
    if not center_basis:
        center_basis = ("Defined centers: none; all nine centers are open",)
    combination = _item(
        key="talent.center-combination",
        title="Why can these abilities connect with one another?",
        subtitle="These stable strengths repeatedly support your abilities.",
        basis=center_basis,
        user=(
            f"Your {'、'.join(_center_name(center.code) for center in defined)}They are not several isolated labels."
            "Centers provide resources, channels connect those resources into ability pathways, and the Profile determines how abilities mature and become visible to others."
            if defined
            else "Your talents are not assembled through a few centers supplying energy continuously, but through a high-resolution sensitivity to people and environments. Your Profile determines how you learn and become visible; the recurring conditions that fit you are the most worthwhile clues to developing your abilities."
        ),
        scenes=tuple(f"{_center_name(center.code)} provides:{CENTER_ENERGY_GUIDES[center.code]['body']}" for center in defined)
        or ("Compare how you perform in different teams, relationships, and spaces. Observe which conditions repeatedly bring clarity to judgment, expression, and action at the same time.",),
        embodied=(
            "When truly mature, you will not merely demonstrate one skill, but connect judgment, rhythm, expression, and delivery into an integrated ability that others can rely on."
            if defined
            else "When truly mature, you can quickly read an environment and, after leaving it, distinguish which abilities are worth keeping and practicing from states merely borrowed from the situation.",
        ),
        blind=(
            "It is easy to treat the part that comes most naturally as something “anyone can do,” and instead pursue abilities that look more impressive in others."
            if defined
            else "Because you perform differently in different environments, you conclude that you have no real talents and instead copy an identity that appears more stable.",
        ),
        stuck=(
            "You have learned many individual skills but have not connected them into an integrated ability that can repeatedly solve problems."
            if defined
            else "You doubt yourself whenever the environment changes and frequently switch directions, but have never identified the conditions that allow your abilities to appear repeatedly.",
        ),
        causes=(
            "Chart mechanism: stable centers and channels together form an energy-supply system that can be used repeatedly; real-life scenario: pursuing only individual skills obscures the complete action already formed by the strengths working together."
            if defined
            else "Chart mechanism: the nine open centers receive and amplify different signals according to the environment; real-life scenario: comparing only whether every output is the same will cause you to miss that the conditions of fit themselves are the stable clue.",
        ),
        practices=("Ask three people who have known you for a long time: when dealing with what kinds of problems am I most natural, most effective, and most myself? Record only the answers that recur.",),
    )
    maturation = _item(
        key="talent.maturation-plan",
        title="Develop your natural eighty points into a hundred.",
        subtitle=f"According to {summary['profile']}’s way of creating a signature work",
        basis=(f"Profile: {summary['profile']}", f"Strategy：{summary['strategy']}", *tuple(f"Channels: {_channel_name(channel)}" for channel in channels)),
        user=(
            "Maturing your talent is not about learning even more, but about deliberately practicing a strength that has already appeared repeatedly, delivering real results, and accumulating evidence."
            f"For {summary['profile']}, you can mature along this path:{_profile_maturation_path(profile_code)}"
        ),
        scenes=("An ability should go through at least six stages: “doing it naturally, practicing consistently, delivering real results, receiving feedback, forming a method, and being chosen consistently.”",),
        embodied=("Others will no longer merely say that you “have a feel for it and have talent,” but will clearly know which problems they should come to you for.",),
        stuck=("You can do many things, learn many things, and have many inspirations, yet have no works, cases, or method that you can explain again.",),
        practices=("Choose one ability from your channels and train on the same subject for four weeks: one piece of work, one instance of real feedback, and one revision to your method each week.",),
        followups=("Based on my chart and actual experiences, help me identify the talent most likely to already have an eighty-point foundation.",),
    )
    return (
        _section("talent-profile", "Why others notice you", "You are often most likely to overlook the things you do naturally.", profile),
        _section("talent-channels", "The abilities that come naturally to you", "Each channel brings a complete ability that can be used repeatedly.", *channel_items),
        _section("talent-system", "How these abilities fit together", "True talent is usually not a single point, but a recurring way of doing things.", combination),
        _section("talent-maturation", "Develop your talent into a signature work.", "Use your work and real results to see clearly which ability is worth practicing over the long term.", maturation),
    )


def _relationship_report(chart: HumanDesignChart) -> tuple[InterpretationMapSection, ...]:
    summary = _summary(chart)
    profile_code = chart.summary.profile.code
    definition_code = chart.summary.definition.code
    connection = _item(
        key="relationship.network-fit",
        title="How do you enter a relationship that genuinely suits you?",
        subtitle=f"{summary['profile']} · {summary['definition']}",
        basis=(f"Profile: {summary['profile']}", f"Definition: {summary['definition']}", f"Strategy：{summary['strategy']}"),
        user=(
            f"{_relationship_profile_guide(profile_code)}"
            f"{DEFINITION_GUIDES.get(definition_code, '')} For you, strong attraction does not equal suitability;"
            f"Relationships must still be confirmed through “{summary['strategy']}” and  {summary['authority_professional']} ’s confirmation."
        ),
        scenes=("For important relationships, first see whether the other person respects your rhythm, boundaries, and need for solitude, then consider how intense the immediate feeling is.",),
        embodied=("A suitable relationship makes it easier for you to speak the truth and make authentic choices, without needing to give excessively in exchange for stability.",),
        blind=("Mistaking “they make me feel connected and completed” for “I must stay in this relationship.”",),
        stuck=("To maintain the connection, you keep adjusting yourself into the person the other needs, until you suddenly want to escape.",),
        practices=("Look back on a relationship in which you felt most comfortable: what did the other person do that meant you did not need to prove yourself, answer quickly, or suppress yourself?",),
    )
    emotional = _relationship_emotion_item(chart)
    open_centers = _centers(chart, False)
    if open_centers:
        attraction = _item(
            key="relationship.attraction-traps",
            title="What are you most likely to mistake for love?",
            subtitle="Open centers amplify attraction and also amplify its costs.",
            basis=tuple(f"{_center_name(center.code)}: Open" for center in open_centers),
            user=(
                f"Your open {'、'.join(_center_name(center.code) for center in open_centers)} can make certain people seem especially attractive."
                "This attraction is a real experience, but cannot replace your way of making decisions. First distinguish whether you genuinely want to get closer, or simply do not want to lose the sense of completeness, certainty, or ease that the other person brings."
            ),
            scenes=tuple(_relationship_open_center_line(center.code) for center in open_centers),
            blind=("The places where you are most easily attracted are often also where you are most likely to lose your boundaries.",),
            stuck=("At first you feel the other person completes you, then later discover that you are increasingly dependent on their emotions, direction, affirmation, or rhythm.",),
            causes=("Chart mechanism: open centers amplify the other person’s stable signals; real-life scenario: at the height of a relationship’s intensity, you may mistake the amplified feeling for a permanent answer.",),
            practices=("Do not make major relationship commitments only while you are together; after leaving the other person’s energy field, see whether the answer is still there.",),
        )
    else:
        attraction = _item(
            key="relationship.attraction-traps",
            title="You do not lack a sense of completeness; look instead at whether you can stand side by side.",
            subtitle="When all nine centers are defined, attraction does not necessarily come from complementarity.",
            basis=("All nine centers are defined", f"Authority：{summary['authority_professional']}"),
            user=(
                "All nine of your centers are defined, so relationships do not mainly depend on the other person completing some part of your energy. What you need to observe more is whether two people who each have a strong rhythm of their own "
                "can negotiate space, responsibilities, and ways of making decisions, rather than one overpowering the other with greater stability."
            ),
            scenes=("When both people are very certain, the test of the relationship is not whether there are feelings, but whether each person’s rhythm and sovereignty can be preserved after disagreement arises.",),
            embodied=("A mature relationship does not require one person to become weaker; you can each be whole and still leave room for genuine negotiation on shared decisions.",),
            blind=("Because you are very certain yourself, you interpret the other person’s different rhythm as procrastination, weakness, or insufficient commitment.",),
            stuck=("The relationship becomes two stable systems pushing against one another; both can explain their reasons clearly, yet increasingly cannot hear each other.",),
            causes=("Chart mechanism: all nine centers have stable ways of functioning; real-life scenario: when both sides insist on their own rhythm during conflict, capability can easily become control rather than cooperation.",),
            practices=("At the next disagreement, first have each person clarify their needs and the costs they cannot bear, then discuss a shared solution. Do not decide who is right by the number of reasons given.",),
        )
    fit = _item(
        key="relationship.fit-conditions",
        title="What kind of relationship suits you better?",
        subtitle="Do not look for a label; confirm four conditions for getting along.",
        basis=_core_basis(chart),
        user="A relationship that suits you must meet at least four conditions: respect your decision-making rhythm, allow you to retain your authentic role, clearly discuss the boundaries of commitment, and return to facts and bodily feelings after conflict.",
        scenes=("The other person can express disappointment without forcing you to agree on the spot; can be close while allowing you solitude; can need you without treating your talents as an unlimited obligation.",),
        embodied=("You will feel that you are living more fully as yourself in the relationship, rather than becoming more skilled at playing a good partner, friend, or collaborator.",),
        stuck=("The relationship appears stable, but your body remains tense and tired and wants to hide; your real needs can only emerge through coldness or an outburst.",),
        practices=("Clarify three statements with important people: what rhythm I need for decisions; what I cannot bear over the long term; and how we pause and return when conflict arises.",),
        followups=("Based on my chart, help me analyze what I am taking on for the other person in a specific relationship.",),
    )
    return (
        _section("relationship-entry", "How you get close to people", "As you get closer to someone, also notice whether you are becoming more like yourself.", connection),
        _section("relationship-emotion", "What is most likely to happen in conflict?", "First distinguish your own feelings, then deal with the emotions amplified in the situation.", emotional),
        _section("relationship-attraction", "Which attractions make you lose yourself?", "Intense feelings do not necessarily mean that this relationship is suitable for the long term.", attraction),
        _section("relationship-fit", "What relationships suit you better?", "Do not guess an ideal type; look only at whether there is respect, boundaries, and space in your actual interactions.", fit),
    )


def _mission_report(chart: HumanDesignChart) -> tuple[InterpretationMapSection, ...]:
    summary = _summary(chart)
    personality_sun = _activation(chart, "personality", "sun")
    personality_earth = _activation(chart, "personality", "earth")
    design_sun = _activation(chart, "design", "sun")
    design_earth = _activation(chart, "design", "earth")
    cross_basis = [f"Name of mission: {summary['cross']}"]
    for label, activation in (
        ("Personality Sun", personality_sun),
        ("Personality Earth", personality_earth),
        ("Design Sun", design_sun),
        ("Design Earth", design_earth),
    ):
        if activation:
            cross_basis.append(f"{label}：{activation.gate}.{activation.line}「{display_gate_theme(activation.gate, activation.gate_theme)}」")
    theme = _item(
        key="mission.cross-theme",
        title=f"Your mission theme: {summary['cross']}",
        subtitle="A mission is not an occupational title, but a recurring central theme in your life.",
        basis=tuple(cross_basis),
        user=(
            f"Your Incarnation Cross is called “{summary['cross']}”. These four Sun and Earth positions together constitute the theme you will repeatedly encounter."
            "It will not directly tell you which job to do, but will tell you what kinds of problems will always call you into the situation, regardless of industry."
        ),
        scenes=tuple(_activation_sentence(label, activation) for label, activation in (
            ("The central theme you consciously recognize", personality_sun),
            ("The practical issues that give the central theme a firm footing", personality_earth),
            ("The strength others first sense in you", design_sun),
            ("The way your body must learn to put things into practice", design_earth),
        ) if activation),
        embodied=("When your mission is lived out, the same kind of value repeatedly appears in different projects, relationships, and life stages. Its form changes, but the central theme does not easily disappear.",),
        blind=("Mistaking your mission for a title forces you to hold on to the form while missing the problems that actually recur.",),
        practices=("List the five most vital things you have done over the past three years. Write only whom they served and what they solved, without job titles, then find the common theme.",),
    )
    role = _item(
        key="mission.role-path",
        title="How do you undertake this mission?",
        subtitle=f"{summary['type']} · {summary['profile']}",
        basis=_core_basis(chart),
        user=(
            f"You will walk this path in your own way: first enter suitable undertakings according to “{summary['strategy']}”, "
            f"then use  {summary['authority_professional']}  to decide whether to invest, and follow {summary['profile']}’s rhythm to let your contribution mature gradually."
        ),
        scenes=(PROFILE_GUIDES.get(chart.summary.profile.code, "Your Profile determines how experience settles into influence."),),
        embodied=("You no longer ask, “What should I ultimately become?” Instead, you become increasingly clear about what is worth continuing to undertake in this way.",),
        stuck=(f"Once you bypass your body and your role’s path, your sense of mission turns into anxiety, and everyday life repeatedly brings “{summary['not_self']}」。",),
        causes=("Chart mechanism: the Incarnation Cross can only be lived through Type, the way you make decisions, and Profile; real-life scenario: defining a grand identity first and forcing the body to comply separates a sense of meaning from vitality.",),
        practices=("Look back at a recent important choice: did it begin according to your way of acting, receive confirmation through your way of deciding, and allow you to mature gradually through your own Profile?",),
    )
    channels = tuple(chart.channels)
    channel_items = (_mission_channels_item(chart, channels),) if channels else (
        _item(
            key="mission.environmental-path",
            title="Your mission manifests through the right environments and relationships.",
            subtitle="When abilities are fluid, selecting your environment means selecting your main direction.",
            basis=("Defined channels: none",),
            user="Your mission will not take shape through a fixed output of the same ability, but will show different aspects among different people and environments. What is truly stable is not a persona, but your recognition of environments: which places allow you to be clear, see the whole picture, and help others see themselves more clearly because of your presence. First choose the right environment, then discuss a long-term role.",
            scenes=("In the very same job, a team that brings you clarity allows you to quickly see the overall state; in a persistently chaotic environment, you will only amplify pressure and begin doubting yourself.",),
            embodied=("When living out your mission, you do not need to maintain a fixed personality, but can consistently choose environments that bring you clarity and also give others authentic feedback.",),
            blind=("Treating adaptability as an obligation to fit everywhere, or mistaking an ability borrowed from a particular environment for an unchanging identity.",),
            stuck=("Constantly changing identities and directions in the hope of finding a permanently certain self, without carefully selecting the people and environments you spend time with over the long term.",),
            causes=("Chart mechanism: when there are no fixed channels, abilities are connected through relationships and environments; real-life scenario: committing to a role before checking the environment may amplify pressure rather than mission over the long term.",),
            practices=("Compare three past environments in which you felt noticeably alive and identify what kinds of people they allowed you to become.",),
        ),
    )
    experiment = _item(
        key="mission.generator-cross" if "generator" in chart.summary.type.code else "mission.ninety-day-experiment",
        title="How to verify that you are living your mission",
        subtitle="There is no need to settle your whole life; first look at 90 days of evidence.",
        basis=(f"Signature: {summary['signature']}", f"Not-Self theme: {summary['not_self']}", f"Strategy：{summary['strategy']}"),
        user="To judge whether a path is the main direction of your mission, do not look at how grand it sounds, but at whether three kinds of evidence appear together after sustained investment: your body has more vitality, your abilities accumulate, and real people change because of your contribution.",
        scenes=("Record once every two weeks: what real problem did I solve; which ability grew stronger; and did my body move closer to satisfaction, success, peace, or surprise, or closer to frustration, bitterness, anger, or disappointment?",),
        embodied=("Your direction becomes increasingly concrete and your actions increasingly plain; you do not need to feel sacred every day, but you will know why you continue.",),
        blind=("Short-term excitement, external applause, and grand narratives can all masquerade as a sense of mission.",),
        stuck=("Frequently switching directions and collecting more and more systems, yet rarely completing a full cycle along one real main direction.",),
        practices=("Choose a theme that has already received a real-world response and work on it for 90 days; deliver something once a week at a fixed time, and every two weeks rate vitality, accumulation of ability, and real impact from 1 to 5.",),
        followups=("Based on my experience over the past three years, help me find repeated evidence of my mission’s main line.",),
    )
    return (
        _section("mission-theme", "The life themes you encounter repeatedly", "The name of the Incarnation Cross is only an entry point; its real theme repeatedly appears in experience.", theme),
        _section("mission-role", "How you will walk this path", "How you make decisions, connect with people, and use your abilities determines how this path unfolds.", role),
        _section("mission-capabilities", "Which abilities help you put things into practice?", "A mission is not something you think up; it leaves results through the abilities you use repeatedly.", *channel_items),
        _section("mission-proof", "Verify your direction over 90 days.", "Do not rush to settle your whole life; first see whether this path makes you stronger and more mature.", experiment),
    )


def _profile_item(chart: HumanDesignChart) -> InterpretationMapItem:
    summary = _summary(chart)
    code = chart.summary.profile.code
    lines = [int(value) for value in code.split("-") if value.isdigit()]
    line_text = tuple(f"{line}Line: {LINE_TALENTS.get(line, 'Let your abilities mature through your own role’s path.')}。" for line in lines)
    channel_names = tuple(_channel_name(channel) for channel in chart.channels[:2])
    if channel_names:
        full_chart_context = (
            f"In you, this role’s path first becomes visible through {'、'.join(channel_names)} these stable abilities;"
            f" whether to use them for the people and matters before you is still confirmed by  {summary['authority_professional']} ."
        )
    else:
        full_chart_context = (
            "In you, abilities depend more on coming together through suitable people and environments; your Profile determines how you learn and become visible,"
            f" and specific commitments still depend on  {summary['authority_professional']} ."
        )
    if code == "2-4":
        user = (
            "There is often a paradox in the talents of the 2/4 Profile: you can already do something at eighty points, but because it comes so easily, you are especially likely to overlook it."
            "The more those around you say you are talented at something, the more likely you are to think “What’s so special about that?” and then go learn what others are good at."
            "Real growth is not about finding another new talent, but returning this natural eighty-point ability to solitude for refinement, then bringing it to a hundred through relationships of trust, works, and small-scale verification."
            f"{full_chart_context}"
        )
        embodied = ("You allow your talent to mature in solitude first, without rushing to present half-developed abilities to everyone; after the right people notice it, you build a reputation through your work and case studies.",)
        blind = ("Treating abilities that others repeatedly recognize as “too ordinary,” and spending most of your time catching up in things others are already good at.",)
        stuck = ("You have learned many things and know many people, yet no ability has been polished consistently enough to represent you.",)
        causes = ("Chart mechanism: Line 2 underestimates natural abilities, while Line 4 obtains opportunities through a network of trust; real-life scenario: when an unfamiliar market is very noisy, you are likely to leave your strengths to imitate popular abilities.",)
        key = "talent.profile-24"
    else:
        guide = PROFILE_GUIDES.get(code, f"{summary['profile']} explains how talent matures and becomes visible, as well as what rhythm of learning and relationships you need.")
        user = (
            f"{guide} Specifically for developing your talents, you need to complete two steps:{_profile_maturation_path(code)}"
            f"{full_chart_context}"
        )
        embodied = ("You accumulate abilities at the rhythm of your own role, no longer rushing yourself along other people’s growth paths.",)
        blind = ("Seeing only the advantages of the Profile without accepting the way of learning it must go through.",)
        stuck = ("Imitating others’ methods of gaining exposure, learning, or acquiring clients, and feeling increasingly unnatural the harder you try.",)
        causes = ("Chart mechanism: the two Lines jointly determine how talent matures and how social interaction occurs; real-life scenario: replacing your role’s rhythm with a popular success template misaligns your abilities with how they become visible.",)
        key = f"talent.profile-{code.replace('-', '')}"
    return _item(
        key=key,
        title=f"{summary['profile']}: How your talent matures",
        subtitle="Not a personality label, but the path by which an ability moves from potential to being seen.",
        basis=(f"Profile: {summary['profile']}", *line_text),
        user=user,
        scenes=line_text,
        embodied=embodied,
        blind=blind,
        stuck=stuck,
        causes=causes,
        practices=("List three things others repeatedly ask you to do that you find easy; choose only abilities that appear at least twice.",),
        followups=(f"Taking my other characteristics into account, {summary['profile']}Which talent am I most likely to overlook?",),
    )


def _profile_maturation_path(code: str) -> str:
    lines = [int(value) for value in code.split("-") if value.isdigit()]
    if len(lines) != 2:
        return "Follow the rhythm of your own role and stabilize your abilities through real delivery and feedback from relationships."
    first = LINE_TALENTS.get(lines[0], "First establish abilities in your own way.")
    second = LINE_TALENTS.get(lines[1], "Then let real relationships and practice test them.")
    return f"{first}; then {second}。"


def _talent_channel_item(chart: HumanDesignChart, channel) -> InterpretationMapItem:
    summary = _summary(chart)
    name = _channel_name(channel)
    expression = CHANNEL_LINES.get(channel.code, "This pathway combines two resources into an ability that can be used repeatedly.")
    misuse = CHANNEL_MISUSES.get(channel.code, "Forcing yourself to use it when the person or timing is wrong turns a natural ability into proving yourself and depletion.")
    return _item(
        key=f"talent.channel-{channel.code}",
        title=f"{name}: The talent you can draw on repeatedly",
        subtitle=f" and {summary['profile']}、{summary['authority_professional']}Understand them together.",
        basis=(f"Defined channels: {name}", f"Profile: {summary['profile']}", f"Authority：{summary['authority_professional']}"),
        user=(
            f"{name} gives you the stable ability of:{expression}。"
            f"For {summary['profile']}, {name} is not a label waiting for you to prove it, but a skill that will be recognized only through real relationships, work, and feedback."
            f"For {name}，{summary['authority_professional']} only answers whether the matter before you is worth investing in; whether it is mature depends on whether you can repeatedly solve the same kind of problem with this ability without exhausting yourself."
        ),
        scenes=(f"In real life, pay attention to:{expression}. Then look at whom this action ultimately helped and what it changed.",),
        embodied=("When lived out, others continually come to you with a specific kind of problem; you also know when to use the ability and when to stop.",),
        blind=(misuse,),
        stuck=(f"{name}When blocked, the ability has not disappeared; it remains only a natural reaction, without forming a repeatable, explainable result.",),
        causes=(f"Chart mechanics: {name} remains stable; real-life scenario: if you bypass {summary['strategy']} and  {summary['authority_professional']}, strengths can easily be used on the wrong person or matter.",),
        practices=(CHANNEL_PRACTICES.get(channel.code, "Look back at three situations in which this ability emerged naturally. Write down the triggering conditions, key actions, and results, and identify what can be repeated."),),
        followups=(f"Taking my other characteristics into account, {name}How is it most likely to be developed into a signature ability?",),
    )


def _wealth_channels_item(chart: HumanDesignChart, channels) -> InterpretationMapItem:
    summary = _summary(chart)
    names = tuple(_channel_name(channel) for channel in channels)
    has_0214 = any(channel.code == "02-14" for channel in channels)
    value_lines = []
    for channel in channels:
        projected = "project" in channel.channel_type.code.lower()
        value_path = "适合用判断、引导和方法形成价值" if projected else "适合做成持续交付或可重复产出"
        value_lines.append(
            f"{_channel_name(channel)}：{CHANNEL_LINES.get(channel.code, '这是一条可以反复调用的能力线路')}；{value_path}。"
        )
    key = "wealth.02-14-main-track" if has_0214 else "wealth.channel-combination"
    if len(channels) == 1:
        title = f"{names[0]}怎样形成价值"
        user = (
            f"{names[0]}在财富上的价值，不是把通道名称拿去售卖，而是把这种能力用于一个结果清楚的问题："
            f"{CHANNEL_LINES.get(channels[0].code, 'Connecting two kinds of resources into a stable ability')}。"
            f"当{summary['profile']}让别人以合适方式认识你，并且 {summary['authority_professional']} 确认这份承诺值得投入，你才更容易把天然能力做成可定价的服务、职责或产品。"
        )
        followup = f"结合我的现实工作，{names[0]}最适合形成哪一种产品、服务或职责？"
    else:
        title = "02-14 等能力怎样共同形成价值" if has_0214 else "你的能力组合怎样形成价值"
        user = (
            f"Your {'、'.join(names)}可以进入同一项交付，但商业价值不来自通道数量，而来自它们最终解决了什么问题。"
            "先用真实案例排出过程：你最先看见什么、接着做了什么、最后替客户减少了什么代价或增加了什么结果；可重复的部分才有资格被定价。"
        )
        followup = "结合我的现实工作，这组能力最适合形成哪一种产品、服务或职责？"
    return _item(
        key=key,
        title=title,
        subtitle="把完整能力组合变成一项清楚、可重复、能定价的交付",
        basis=tuple(f"Defined channels: {name}" for name in names),
        user=user,
        scenes=tuple(value_lines),
        embodied=("客户能说清你解决了什么问题，你也能用相似步骤再次交付，而不是每次靠临场救火。",),
        blind=("天然能力常被免费用来帮忙；如果不记录过程和结果，别人只能觉得你人很好，却不知道该购买什么。",),
        stuck=("事情做了很多，口碑也不差，但每次都从零开始，收入无法随着经验积累而提高。",),
        causes=("盘面机制：稳定通道会重复出现，却不会自动变成产品；现实场景：只临时救场、不提炼共同问题，市场就看不见这套能力组合。",),
        practices=("选一次最有效的帮助，写清客户原来的问题、你的三个关键动作和最后结果，再用同一结构验证第二次。",),
        followups=(followup,),
    )


def _wealth_boundary_item(chart: HumanDesignChart) -> InterpretationMapItem:
    summary = _summary(chart)
    open_centers = _centers(chart, False)
    open_codes = {center.code for center in open_centers}
    risks = []
    practices = []
    if "heart" in open_codes:
        risks.append("意志力中心开放：为了证明自己值钱，容易低价、多送、先承诺后计算成本。")
        practices.append("报价前先写清交付范围、修改次数和不包含事项，不用多做证明价值。")
    if "root" in open_codes:
        risks.append("根部中心开放：客户一催就把对方的紧急程度当成自己的优先级。")
        practices.append("所有“很急”的需求都换算成明确加急成本和新的交付时间。")
    if "solar-plexus" in open_codes:
        risks.append("情绪中心开放：为了避免对方失望，当场接受额外要求。")
        practices.append("新增需求不当场答应，统一在离开对话后书面确认范围和价格。")
    if "sacral" in open_codes:
        risks.append("荐骨中心开放：容易把别人的持续工作能力当成自己的正常电量。")
        practices.append("用可交付结果而不是在线时长定价，并给工作设置明确停止点。")
    if not risks:
        risks.append("你的中心较稳定，主要风险不是借到别人的压力，而是因为能扛就把所有责任都留在自己身上。")
        practices.append("每个新承诺都先检查资源容量，不用“我能做”替代“这值得我做”。")
    basis = tuple(f"Open centers: {_center_name(center.code)}" for center in open_centers)
    if not basis:
        basis = ("All nine centers are defined", f"Authority：{summary['authority_professional']}")
    cause = (
        "盘面机制：开放中心会放大证明、赶快和避免冲突的压力；现实场景：报价或合作谈判里，你可能先照顾对方感受，最后才计算自己的成本。"
        if open_centers
        else "盘面机制：九个中心都能稳定供能，但稳定不等于容量无限；现实场景：因为你确实能负责、能推进，合作方会持续把额外任务留给你。"
    )
    return _item(
        key="wealth.promise-boundary",
        title="什么最容易让你赚得多、剩得少",
        subtitle="财富损耗常发生在承诺时，而不是花钱时",
        basis=basis,
        user="保财首先是保护时间、注意力、交付边界和议价权。真正危险的不是一次消费，而是一个会持续吞噬资源的错误承诺。",
        scenes=tuple(risks),
        blind=("把客户满意等同于无限配合，把负责等同于所有问题都自己兜底。",),
        stuck=("收入看起来不低，但修改、沟通、救火和情绪劳动不断增加，实际时薪越来越低。",),
        causes=(cause,),
        practices=tuple(practices),
        followups=("结合我现在的工作，帮我写一套更适合我的报价和承诺边界。",),
    )


def _relationship_emotion_item(chart: HumanDesignChart) -> InterpretationMapItem:
    emotional = next((center for center in chart.centers if center.code == "solar-plexus"), None)
    defined = bool(emotional and emotional.defined)
    if defined:
        user = "你的情绪中心已定义，情绪有自己的波。关系中的清晰不是“现在感觉很强”，而是走过高点和低点之后，答案是否仍然存在。"
        scenes = ("高点容易过度承诺，低点容易否定整段关系；两边都先不作最终决定。",)
        practice = "争执或重大承诺后至少隔一晚，再用平稳状态下的答案继续谈。"
    else:
        user = "你的情绪中心开放，会放大对方和现场的情绪。你可能比对方更难受，于是急着安抚、道歉或答应，只为了让情绪赶快结束。"
        scenes = ("对方失望时，你容易先怀疑是不是自己做错了；对方生气时，你容易跳过自己的需要去恢复和平。",)
        practice = "冲突时先暂停，不急着解释和解决；离开现场后分辨哪些感受仍然属于你。"
    return _item(
        key="relationship.emotional-boundary",
        title="冲突中怎样不丢掉自己",
        subtitle="情绪强度不能替你作决定",
        basis=(f"情绪中心：{'Defined' if defined else 'Open'}",),
        user=user,
        scenes=scenes,
        embodied=("你可以感受到情绪，也可以不在情绪最高处决定关系的方向。",),
        blind=("把立刻恢复和谐当成关系成熟，实际上真实问题可能只是被压了下去。",),
        stuck=("当场答应、事后后悔；表面没冲突，身体却越来越不想靠近。",),
        causes=("盘面机制：情绪波或情绪放大会暂时改变感受强度；现实场景：对方要求马上给答案时，你容易用结束不舒服来代替真正清晰。",),
        practices=(practice,),
        followups=("拿我最近一次冲突，帮我分辨当时哪些感受可能被放大了。",),
    )


def _mission_channels_item(chart: HumanDesignChart, channels) -> InterpretationMapItem:
    summary = _summary(chart)
    names = tuple(_channel_name(channel) for channel in channels)
    expressions = tuple(
        f"{_channel_name(channel)}：{CHANNEL_LINES.get(channel.code, '这条能力线路会反复参与到你的长期贡献中')}。"
        for channel in channels
    )
    if len(channels) == 1:
        user = (
            f"{names[0]}不是你的使命本身，而是让「{summary['cross']}」落进现实的一条稳定能力线路。"
            f"它具体会带来：{CHANNEL_LINES.get(channels[0].code, '这条能力线路会反复参与到你的长期贡献中')}。"
            f"这项能力要通过{summary['profile']}的人生路径成熟，并由 {summary['authority_professional']} 判断眼前的人和事情是否值得投入。"
        )
        embodied = "当这条能力长期服务同一类真实问题时，使命会从抽象感觉变成别人能感受到的贡献。"
        blind = "把最强的一条能力直接等同于使命，结果不分对象地重复使用，主线反而只剩惯性。"
        practice = "从过去有效的项目里选一个真实问题，让这条能力连续服务 90 天；每两周记录一次具体结果和自己的生命力。"
    else:
        user = (
            f"Your {'、'.join(names)} is “{summary['cross']}」落地时可以反复使用的能力。"
            "这些能力不必各自发展成一份身份；先看它们在同一项贡献里实际承担了哪些步骤，再用结果判断哪条组合值得长期积累。"
        )
        embodied = "当这些能力长期服务同一类人和问题时，使命会从抽象感觉变成别人能感受到的真实贡献。"
        blind = "只追求使命主题听起来正确，却没有让能力持续服务现实；或者每项能力都另开一个方向，主线始终无法积累。"
        practice = "从过去有效的项目里选一个真实问题，让这些能力连续服务 90 天，不先扩大身份，只记录结果。"
    return _item(
        key="mission.channel-combination",
        title="使命靠哪些真实能力落地",
        subtitle="使命不是意义感，而是能力长期服务于同一类真实问题",
        basis=tuple(f"Defined channels: {name}" for name in names),
        user=user,
        scenes=expressions,
        embodied=(embodied,),
        blind=(blind,),
        stuck=("总在寻找更准确的身份说明，却很少把一项已经有效的贡献连续做完一个周期。",),
        practices=(practice,),
    )


def _relationship_open_center_line(code: str) -> str:
    lines = {
        "head": "头顶中心开放：容易被对方的问题占满头脑，把替对方想明白当成亲密。",
        "ajna": "阿姬娜中心开放：容易为了关系稳定而认同对方的观点，害怕自己显得不确定。",
        "throat": "喉咙中心开放：容易为了被看见而多说，或在不合适的时机解释自己。",
        "g": "G中心开放：容易被有方向感的人吸引，再把对方的路当成自己的路。",
        "heart": "意志力中心开放：容易用付出、承诺和比较证明自己值得被爱。",
        "spleen": "脾中心开放：容易留在熟悉但不健康的关系里，因为离开让身体不安。",
        "solar-plexus": "情绪中心开放：容易替对方承担情绪，只求冲突赶快结束。",
        "sacral": "荐骨中心开放：容易跟着对方的工作和生活节奏一直撑，不知道什么时候该停。",
        "root": "根部中心开放：容易在对方催促时赶快承诺，把紧迫感误认成关系需要。",
    }
    return lines.get(code, f"{_center_name(code)}开放：关系现场会放大这里的感受，需要离开现场再判断。")


def _relationship_profile_guide(code: str) -> str:
    if code == "2-4":
        return "你既需要不被打扰的独处，也需要从信任网络中自然进入关系；越被催着社交或立刻靠近，越难分辨真实意愿。"
    lines = [int(value) for value in code.split("-") if value.isdigit()]
    if len(lines) == 2:
        return (
            f"你以{lines[0]}爻的学习方式进入亲密，也会在关系中呈现{lines[1]}爻的社会角色。"
            "适合你的关系需要允许这两种节奏同时存在。"
        )
    return "你需要按自己的人生角色节奏建立连接，而不是复制别人靠近和承诺的速度。"


def _activation(chart: HumanDesignChart, imprint: str, planet: str):
    data = chart.personality if imprint == "personality" else chart.design
    return next((activation for activation in data.activations if activation.planet_code == planet), None)


def _activation_sentence(label: str, activation) -> str:
    theme = display_gate_theme(activation.gate, activation.gate_theme)
    return f"{label}：{activation.gate}.{activation.line}「{theme}」。观察这个主题怎样在你重要选择和长期贡献中反复出现。"


def _authority_guide(code: str) -> str:
    guide = AUTHORITY_GUIDES.get(code, "决定要回到你自己的内在信号，而不是只看利弊表。")
    replacements = {
        "Sacral Authority": "Sacral Authority",
        "Emotional Authority": "Emotional Authority",
        "Splenic Authority": "Splenic Authority",
        "意志权威": "Ego Authority",
        "Self-Projected Authority": "Self-Projected Authority",
        "Outer Authority": "Environmental Authority",
        "Lunar Authority": "Lunar Authority",
    }
    for source, target in replacements.items():
        guide = guide.replace(source, target)
    return guide


def _summary(chart: HumanDesignChart) -> dict[str, str]:
    authority = display_authority(chart.summary.authority.code, chart.summary.authority.label)
    return {
        "type": display_type(chart.summary.type.code, chart.summary.type.label),
        "strategy": display_strategy(chart.summary.strategy.code, chart.summary.strategy.label),
        "authority": authority,
        "authority_professional": display_authority_professional(chart.summary.authority.code, authority),
        "profile": display_profile(chart.summary.profile.code, chart.summary.profile.label),
        "definition": display_definition(chart.summary.definition.code, chart.summary.definition.label),
        "cross": display_incarnation_cross(chart.summary.incarnation_cross.code, chart.summary.incarnation_cross.label),
        "signature": display_signature(chart.summary.signature.code, chart.summary.signature.label),
        "not_self": display_not_self(chart.summary.not_self_theme.code, chart.summary.not_self_theme.label),
    }


def _core_basis(chart: HumanDesignChart) -> tuple[str, ...]:
    summary = _summary(chart)
    return (
        f"Type: {summary['type']}",
        f"Strategy：{summary['strategy']}",
        f"Authority：{summary['authority_professional']}",
        f"Profile: {summary['profile']}",
        f"Definition: {summary['definition']}",
    )


def _centers(chart: HumanDesignChart, defined: bool):
    return tuple(center for center in chart.centers if center.defined is defined)


def _center_names(chart: HumanDesignChart, defined: bool) -> tuple[str, ...]:
    return tuple(_center_name(center.code) for center in _centers(chart, defined))


def _center_name(code: str) -> str:
    return normalize_center_title(CENTER_LABELS.get(code, code))


def _channel_name(channel) -> str:
    return f"{channel.code}「{display_channel_label(channel.code, channel.label)}」"


def _channel_names(chart: HumanDesignChart) -> tuple[str, ...]:
    return tuple(_channel_name(channel) for channel in chart.channels)


def _section(key: str, title: str, intro: str, *items: InterpretationMapItem) -> InterpretationMapSection:
    return InterpretationMapSection(key=key, title=title, intro=intro, items=tuple(items))


def _item(
    *,
    key: str,
    title: str,
    subtitle: str,
    basis: Iterable[str],
    user: str,
    scenes: Iterable[str] = (),
    embodied: Iterable[str] = (),
    blind: Iterable[str] = (),
    stuck: Iterable[str] = (),
    causes: Iterable[str] = (),
    practices: Iterable[str] = (),
    followups: Iterable[str] = (),
) -> InterpretationMapItem:
    scene_values = tuple(scenes)
    embodied_values = tuple(embodied)
    blind_values = tuple(blind)
    stuck_values = tuple(stuck)
    cause_values = tuple(causes)
    practice_values = tuple(practices)
    diagnosis_depth = (
        "deep"
        if all((embodied_values, blind_values, stuck_values, cause_values))
        else "standard"
    )
    return InterpretationMapItem(
        key=key,
        title=title,
        subtitle=subtitle,
        diagnosis_depth=diagnosis_depth,
        chart_basis=tuple(basis),
        professional_basis="",
        user_language=user,
        life_scenes=scene_values,
        embodied_expression=embodied_values,
        blind_spots=blind_values,
        stuck_patterns=stuck_values,
        stuck_causes=cause_values,
        common_blocks=(),
        practices=practice_values,
        followup_questions=tuple(followups),
        source_atom_ids=(),
        sources=(),
    )
