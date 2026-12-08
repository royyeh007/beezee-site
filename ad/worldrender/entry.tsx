import { renderToStaticMarkup } from 'react-dom/server';
import * as React from 'react';
import { stageAt, HoneyComb, WORLD_COUNT } from '/mnt/user-data/uploads/beezee/src/design/honey/index';
import { W, H } from '/mnt/user-data/uploads/beezee/src/design/honey/shapes';
import Svg from 'react-native-svg';
export function scene(index: number) {
  const s = stageAt(index); const { Scene } = s.world;
  return { key: s.world.key, stage: s.key, worldNo: s.worldNo, pos: s.pos,
    svg: renderToStaticMarkup(<Svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} preserveAspectRatio="xMidYMid slice"><Scene n={s.n} q={0} id={`s${index}`} /></Svg>) };
}
export function comb(index: number, filled: number, today: number | null = null, id = 'c') {
  return renderToStaticMarkup(<HoneyComb stage={stageAt(index)} filled={filled} today={today} size={200} id={id} />);
}
export const count = WORLD_COUNT; export const dims = { W, H };
