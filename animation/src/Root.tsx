import React from "react";
import { AbsoluteFill, CalculateMetadataFunction, Composition, Sequence } from "remotion";
import { placeholder, SceneProvider, Timeline } from "./lib/timeline";
import { registry } from "./scenes";
import { color, font } from "./lib/theme";
import { ChannelBanner, ChannelIcon, Thumb } from "./thumbs";
import { ThumbV2 } from "./kit/ThumbV2";
import { DossierCover } from "./scenes/v3/dossier";
import { BlocksCover } from "./scenes/blocks/Blocks3D";
import { MechPreview } from "./MechPreview";

type Props = { timeline: Timeline };
/** the cover follows the look of the Short it belongs to */
const Cover: React.FC<any> = (p) => (p.visual?.kind === "blocks" ? <BlocksCover {...p} /> : <DossierCover {...p} />);

const Missing: React.FC<{ name: string }> = ({ name }) => (
  <AbsoluteFill style={{ background: color.red, color: "#fff", fontFamily: font.mono, fontSize: 48, alignItems: "center", justifyContent: "center" }}>
    Missing scene component: {name}
  </AbsoluteFill>
);

export const Episode: React.FC<Props> = ({ timeline }) => (
  <AbsoluteFill style={{ background: color.ground }}>
    {timeline.scenes.map((sc) => {
      const C = registry[sc.component];
      return (
        <Sequence key={sc.id} from={sc.from} durationInFrames={sc.frames} name={sc.id}>
          <SceneProvider scene={sc} tl={timeline}>
            {C ? <C {...sc.props} /> : <Missing name={sc.component} />}
          </SceneProvider>
        </Sequence>
      );
    })}
  </AbsoluteFill>
);

const meta: CalculateMetadataFunction<Props> = ({ props }) => ({
  durationInFrames: Math.max(1, props.timeline.frames),
  fps: props.timeline.fps,
  width: props.timeline.width,
  height: props.timeline.height,
});

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="Landscape" component={Episode} defaultProps={{ timeline: placeholder }} calculateMetadata={meta} width={1920} height={1080} fps={30} durationInFrames={90} />
    <Composition id="ChannelIcon" component={ChannelIcon} width={800} height={800} fps={30} durationInFrames={1} />
    <Composition id="ChannelBanner" component={ChannelBanner} defaultProps={{ name: "What Hides Inside" }} width={2560} height={1440} fps={30} durationInFrames={1} />
    <Composition id="Thumb" component={Thumb} defaultProps={{ id: "B1" }} width={1280} height={720} fps={30} durationInFrames={1} />
    <Composition id="ThumbShort" component={ThumbV2} defaultProps={{ spec: { pal: "grape" as const, lines: ["*Preview*"] } }} width={1080} height={1920} fps={30} durationInFrames={1} />
    <Composition id="ThumbLong" component={ThumbV2} defaultProps={{ spec: { pal: "grape" as const, lines: ["*Preview*"] } }} width={1280} height={720} fps={30} durationInFrames={1} />
    <Composition id="MechPreview" component={MechPreview} defaultProps={{ id: "", seconds: 6, words: [] }}
      calculateMetadata={({ props }) => ({ durationInFrames: Math.max(30, Math.round(props.seconds * 30)) })} width={1080} height={1920} fps={30} durationInFrames={180} />
    <Composition id="DossierCover" component={Cover} defaultProps={{ lines: ["Preview"], red: "", year: "" }} width={1080} height={1920} fps={30} durationInFrames={1} />
    <Composition id="Portrait" component={Episode} defaultProps={{ timeline: { ...placeholder, width: 1080, height: 1920 } }} calculateMetadata={meta} width={1080} height={1920} fps={30} durationInFrames={90} />
  </>
);
